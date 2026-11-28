"""示范库：Markdown → JSONL 转换、加载、审核状态检查、两种 projection、可复现的示范选择。

原则（Pilot 2 计划 §4）：
  * 以研究者**最终修改的 renderable backbone 与 Q2** 为准；Markdown 里各条件的“已渲染 implicit 故事”没有逐个改动，
    因此一律由 backbone 经 render_pairs 的确定性渲染**重建**，不使用 Markdown 里的旧故事（只比对并在报告里列出差异）；
  * 研究者审核备注只保存为溯源信息（review.researcher_notes），**绝不进入任何 projection**；
  * 只有研究者标为 approved 的等级才会被注入；`proposed` 只供 dry-run 预览（include_statuses）；
  * 不补写不存在的级别、不擅自修 gold：Markdown 没有、或与最终 backbone/Q2 不一致的字段，一律写在
    demo_conversion_meta_v1.json 里并带说明，转换报告逐项列出，等研究者确认；
  * 两种 projection 是同一批原始材料的两个视图，且用与真实请求相同的 payload 构造函数（prompts_v2）生成输入。
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from common import file_sha256, read_jsonl, write_jsonl
from prompts_v2 import family_payload, propose_payload
from render_pairs import render_variants
from schemas import KnowledgeRecord, SettingDomain
from schemas_v2 import (
    EXPECTED_OP_COUNT, FamilyV2Output, FrozenSharedContext, LEVELS, LevelBundle, ProposeBundlesV2Output, R_CODE,
    SharedAnswerVariants,
)
from validate_v2 import check_family_v2, has_errors

DEMO_VERSION = "v1"
DEMO_FACT_STATUS = "demonstration_only_pending_researcher_approval"
LEVEL_STATUSES = ("approved", "proposed", "pending_review", "excluded")
APPROVED_ONLY = frozenset({"approved"})
PREVIEW_STATUSES = frozenset({"approved", "proposed"})
DEMO_PRONOUNS = "she/her"          # 示范里的人物（Hannah/Ava/Ella/Nora/Clara）都按 feminine 组处理


class DemoError(ValueError):
    pass


class DemoNotApproved(DemoError):
    pass


# =========================================================================== 1. Markdown 解析
def _fld(text: str, label: str) -> str | None:
    m = re.search(r"^\*\*" + re.escape(label) + r":\*\*\s*(.+)$", text, re.M)
    return m.group(1).strip() if m else None


def _codeblock(text: str, label: str) -> str | None:
    m = re.search(r"\*\*" + re.escape(label) + r":\*\*\s*```text\n(.*?)\n```", text, re.S)
    return m.group(1).strip() if m else None


def _split_variants(s: str) -> list[str]:
    return [p.strip() for p in re.split(r"\s+/\s+", s.strip()) if p.strip()]


def _strip_md_links(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)).strip()


@dataclass
class ParsedLevel:
    level: str
    title: str
    bundle_text: str | None
    action_type: str | None
    goal_constraints: str | None
    demand: str | None
    rule: str | None
    golds: dict[str, tuple[str, str]]
    ops: list[dict[str, Any]]
    backbone: str
    q2: str
    md_story_aligned: str | None
    md_story_conflicting: str | None
    notes: str | None


@dataclass
class ParsedDemo:
    demo_id: str
    title: str
    table: dict[str, str]
    sources_line: str
    backbone: str
    explicit_aligned: str
    explicit_conflicting: str
    q0: tuple[str, str]
    q1: tuple[str, str]
    q3: tuple[str, str]
    levels: dict[str, ParsedLevel] = field(default_factory=dict)


def _parse_level(level_id: str, title: str, text: str) -> ParsedLevel:
    level = level_id.rsplit("-", 1)[1]
    golds = {m.group(1): (m.group(2).strip(), m.group(3).strip())
             for m in re.finditer(r"^\|\s*(Q[123])\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|\s*$", text, re.M)}
    ops: list[dict[str, Any]] = []
    for m in re.finditer(r"^\|\s*(R\d)\b[^|]*\|\s*(.+?)\s*\|\s*(.+?)\s*\|\s*$", text, re.M):
        def io(cell: str) -> dict[str, str]:
            a, _, b = cell.rpartition("→")
            if not a:
                raise DemoError(f"{level_id}: 操作表单元格缺少 '→': {cell!r}")
            return {"input": a.strip(), "output": b.strip()}
        ops.append({"code": m.group(1), "operation_type": R_CODE[m.group(1)], "aligned": io(m.group(2)),
                    "conflicting": io(m.group(3))})
    backbone = _codeblock(text, "Renderable backbone")
    q2 = _fld(text, "Q2")
    if not backbone or not q2:
        raise DemoError(f"{level_id}: 缺少 Renderable backbone 或 Q2")
    def story(label: str) -> str | None:
        m = re.search(r"\*\*Implicit " + label + r" \(\d+ words\):\*\*\s*\n\s*>\s*(.+)", text)
        return m.group(1).strip() if m else None
    at = re.search(r"^\*\*Action type:\*\*\s*(A\d)", text, re.M)
    return ParsedLevel(
        level=level, title=title, bundle_text=_fld(text, "Bundle / intended action"),
        action_type=at.group(1) if at else None, goal_constraints=_fld(text, "Goal and constraints"),
        demand=(re.match(r"(D\d)", _fld(text, "Intended reasoning demand") or "") or [None, None])[1],
        rule=_fld(text, "Belief-to-action rule"), golds=golds, ops=ops, backbone=backbone, q2=q2,
        md_story_aligned=story("aligned"), md_story_conflicting=story("conflicting"),
        notes=_fld(text, "Researcher review notes"),
    )


def parse_markdown(text: str) -> dict[str, ParsedDemo]:
    text = text.replace("\r\n", "\n")
    h2 = [m.start() for m in re.finditer(r"^## ", text, re.M)] + [len(text)]
    demos: dict[str, ParsedDemo] = {}
    for m in re.finditer(r"^## \d+\. (DEMO\d\d) — (.+)$", text, re.M):
        end = min(p for p in h2 if p > m.start())
        sec = text[m.start():end]
        demo_id, title = m.group(1), m.group(2).strip()
        first_level = re.search(r"^### " + demo_id + r"-D[012] — ", sec, re.M)
        pre = sec[:first_level.start()] if first_level else sec
        table: dict[str, str] = {}
        region = pre.split("**Shared belief-acquisition backbone:**")[0]
        for tm in re.finditer(r"^\|\s*([^|]+?)\s*\|\s*(.+?)\s*\|\s*$", region, re.M):
            k, v = tm.group(1), tm.group(2)
            if k in ("Field",) or set(k) <= {"-", " "}:
                continue
            table[k] = v
        sources = _fld(region, "Original fact sources") or _fld(region, "Fact sources and scope") or ""
        qrows: dict[str, tuple[str, str]] = {}
        for qm in re.finditer(r"^\|\s*(Q[013])[^|]*?:\s*(.+?)\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|\s*$", pre, re.M):
            qrows[qm.group(1)] = (qm.group(2).strip(), qm.group(3).strip(), qm.group(4).strip())  # type: ignore[assignment]
        # Q 行形如 | Q1: question | aligned gold | conflicting gold |
        def q(key: str) -> tuple[str, str]:
            r = qrows.get(key)
            if not r:
                raise DemoError(f"{demo_id}: 缺少共享问题 {key}")
            return r[0], (r[1] + "\u0001" + r[2])        # 问题文字, 两个 gold 用分隔符拼接，后面再拆
        bb = _codeblock(pre, "Shared belief-acquisition backbone")
        ea = _fld(pre, "Fixed explicit insertion (aligned)")
        ec = _fld(pre, "Fixed explicit insertion (conflicting)")
        if not (bb and ea and ec):
            raise DemoError(f"{demo_id}: 缺少共享 backbone 或固定 explicit 句")
        pd = ParsedDemo(demo_id, title, table, sources, bb, ea, ec, q("Q0"), q("Q1"), q("Q3"))
        lmatches = list(re.finditer(r"^### (" + demo_id + r"-D[012]) — (.+)$", sec, re.M))
        for i, lm in enumerate(lmatches):
            stop = len(sec)
            nxt = re.search(r"^(### |---\s*$)", sec[lm.end():], re.M)
            if nxt:
                stop = lm.end() + nxt.start()
            pl = _parse_level(lm.group(1), lm.group(2).strip(), sec[lm.start():stop])
            pd.levels[pl.level] = pl
        demos[demo_id] = pd
    if not demos:
        raise DemoError("没有解析到任何 DEMO 小节")
    return demos


# =========================================================================== 2. 构建 JSONL 记录
def _two(s: str) -> tuple[str, str]:
    a, b = s.split("\u0001")
    return a, b


def _primary(s: str) -> str:
    return _split_variants(s)[0]


def _proposition(sentence: str, agent: str) -> str:
    m = re.fullmatch(re.escape(agent) + r" believes that (.+)\.", sentence.strip())
    if not m:
        raise DemoError(f"固定 explicit 句不符合 '<Name> believes that <proposition>.': {sentence!r}")
    return m.group(1)


def build_demo(pd: ParsedDemo, meta: dict[str, Any], level_status: dict[str, str]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """返回 (JSONL 记录, 转换条目列表)。转换条目 = 报告里要逐项列出的事实/问题。"""
    items: list[dict[str, Any]] = []
    def note(kind: str, msg: str, level: str | None = None) -> None:
        items.append({"demo_id": pd.demo_id, "level": level, "kind": kind, "message": msg})

    t = pd.table
    m_title = re.search(r"/\s*(K\d\d)\b", pd.title)
    fact_id = meta.get("fact_id") or (m_title.group(1) if m_title else None)
    if not fact_id:
        raise DemoError(f"{pd.demo_id}: 无法确定 fact_id（请在 meta 里提供）")
    agent = t["Agent"].strip()
    category = t.get("Original knowledge category") or t.get("Knowledge category")
    category = (category or "").strip("` ")
    q0_text, q0g = pd.q0[0], _two(pd.q0[1])
    q1_text, q1g = pd.q1[0], _two(pd.q1[1])
    q3_text, q3g = pd.q3[0], _two(pd.q3[1])
    scope = t.get("Scope")
    if scope is None:
        scope = _strip_md_links(pd.sources_line)
        note("scope_from_sources_paragraph", "表格没有 Scope 行，qualification_notes 取自 'Fact sources and scope' 段落（去掉链接）")
    urls = [u.rstrip(".,;)") for u in re.findall(r"https?://[^\s)\]>]+", pd.sources_line)]
    fact = KnowledgeRecord(
        fact_id=fact_id, knowledge_category=category, world_fact=t["World fact"], aligned_claim=t["Aligned source claim"],
        conflicting_claim=t["Conflicting source claim"], world_gold=_primary(q0g[0]), conflicting_belief_gold=_primary(q1g[1]),
        pretest_question=q0_text, pretest_accepted_answers=list(dict.fromkeys(_split_variants(q0g[0]))),
        qualification_notes=scope, source_urls=urls, review_flags=[], fact_status=DEMO_FACT_STATUS,
    )
    if meta.get("fact_version_note"):
        note("fact_version", meta["fact_version_note"])
    if "pretest_accepted_answers" not in meta:
        note("derived_field", "pretest_accepted_answers 仅取 Markdown 里 Q0 的参考答案（及其 '/' 同义写法），未另行补充同义词")

    tpl = re.match(r"(T\d[AC]?)", t["Template"]).group(1)             # type: ignore[union-attr]
    primary_action = re.match(r"(A\d)", t["Preferred action type"]).group(1)   # type: ignore[union-attr]
    cues = re.findall(r"B\d", t["Belief-support cues"])
    dom, _, label = t["Setting"].partition(";")
    domain = meta.get("setting_domain") or dom.strip()
    if domain not in SettingDomain.__args__:                          # type: ignore[attr-defined]
        raise DemoError(f"{pd.demo_id}: setting_domain {domain!r} 不是受控场景域（请在 meta 里提供）")
    setting_label = meta.get("setting_label") or label.strip()
    if "setting_domain" in meta:
        note("meta_override", f"setting_domain/setting_label 取自 meta（Markdown 写的是 {t['Setting']!r}，不是受控场景域）")
    source_type = meta.get("source_type")
    if not source_type:
        raise DemoError(f"{pd.demo_id}: meta 缺少 source_type")
    note("drafted_field", f"source_type={source_type!r}、shared_goal_context 为 Claude Code 起草（Markdown 未提供），待确认")

    claim_a, claim_c = fact.aligned_claim, fact.conflicting_claim
    prop_a, prop_c = _proposition(pd.explicit_aligned, agent), _proposition(pd.explicit_conflicting, agent)
    shared_ctx = FrozenSharedContext(
        context_id=f"{pd.demo_id}-SC", fact_id=fact_id, template_id=tpl, agent_name=agent, name_pool_group="feminine",   # type: ignore[arg-type]
        setting_domain=domain, setting=setting_label, source_type=source_type, belief_cue_ids=cues,              # type: ignore[arg-type]
        backbone=pd.backbone, claim_span_aligned=claim_a, claim_span_conflicting=claim_c,
        belief_proposition_aligned=prop_a, belief_proposition_conflicting=prop_c, belief_question=q1_text,
        reality_question=q3_text, q1_gold_aligned=_primary(q1g[0]), q1_gold_conflicting=_primary(q1g[1]),
        q3_gold=_primary(q3g[0]),
        answer_variants=SharedAnswerVariants(q1_aligned=_split_variants(q1g[0]), q1_conflicting=_split_variants(q1g[1]),
                                              q3=_split_variants(q3g[0])),
        risk_flags=[], risk_notes="",
    )
    if shared_ctx.q3_gold != fact.world_gold:
        note("gold_check", f"Q3 gold {shared_ctx.q3_gold!r} 与 Q0 gold {fact.world_gold!r} 不同")

    lv_meta_all = meta.get("levels", {})
    bundles: dict[str, LevelBundle] = {}
    families: dict[str, dict[str, Any]] = {}
    archived: dict[str, Any] = {}
    story_diffs: dict[str, dict[str, Any]] = {}
    for level in LEVELS:
        pl = pd.levels.get(level)
        if pl is None:
            continue
        status = level_status.get(level, "pending_review")
        if status == "excluded":
            archived[level] = {"reason": "researcher/plan: excluded from callable pool (kept as historical record only)",
                               "renderable_backbone": pl.backbone, "q2": pl.q2,
                               "golds": {k: list(v) for k, v in pl.golds.items()}, "operations": pl.ops}
            note("archived_level", f"{level} 标为 excluded：只作历史记录保存，不进入 projection", level)
            continue
        lm = lv_meta_all.get(level, {})
        if not pl.backbone.startswith(pd.backbone):
            raise DemoError(f"{pd.demo_id}-{level}: backbone 没有以共享 backbone 开头")
        action_type = pl.action_type or primary_action
        golds = pl.golds
        a_gold = lm.get("aligned_action_gold") or _primary(golds["Q2"][0])
        c_gold = lm.get("conflicting_action_gold") or _primary(golds["Q2"][1])
        def chain(branch: str) -> list[dict[str, str]]:
            ov = lm.get(f"reasoning_chain_{branch}_override")
            if ov is not None:
                return ov
            return [{"operation_type": o["operation_type"], **o[branch]} for o in pl.ops]
        if f"reasoning_chain_aligned_override" in lm:
            note("meta_correction", "operation 表（两个分支）按研究者最终 backbone 重建，覆盖 Markdown 中的旧表", level)
        if "gold_correction_reason" in lm:
            note("meta_correction", f"Q2 golds 改为 {a_gold!r} / {c_gold!r}。原因：{lm['gold_correction_reason']}", level)
        goal_task = lm.get("goal_task") or pl.bundle_text
        constraints = lm.get("action_constraints") or pl.goal_constraints
        if not constraints or constraints.lower().startswith("see the downstream task"):
            raise DemoError(f"{pd.demo_id}-{level}: 需要在 meta 里提供 action_constraints")
        if "goal_task" in lm:
            note("drafted_field", "goal_task / action_constraints / target_output 为 Claude Code 据最终 backbone 起草（Markdown 写的是 'See the downstream task…'），待确认", level)
        target = lm.get("target_output") or pl.q2
        rule = lm.get("belief_to_action_rule") or pl.rule
        want = EXPECTED_OP_COUNT[level]
        if pl.demand != level or len(pl.ops) != want and "reasoning_chain_aligned_override" not in lm:
            note("level_check", f"Markdown 声明 {pl.demand}，操作表 {len(pl.ops)} 行，目标 {want}", level)
        ca, cc = chain("aligned"), chain("conflicting")
        types = [s["operation_type"] for s in ca]
        lb = LevelBundle(
            reasoning_demand=level, status="bundle_proposed", bundle_id=f"{fact_id}-{level}", failure_reason=None,   # type: ignore[arg-type]
            goal_task=goal_task, action_constraints=constraints, action_type=action_type, target_output=target,     # type: ignore[arg-type]
            aligned_action_gold=a_gold, conflicting_action_gold=c_gold, belief_to_action_rule=rule,
            auxiliary_operation_count=len(types), auxiliary_operation_types=types, reasoning_chain_aligned=ca,        # type: ignore[arg-type]
            reasoning_chain_conflicting=cc, matching_notes=lm["matching_notes"], risk_flags=lm.get("risk_flags", []),
            risk_notes=lm.get("risk_notes", ""),
        )
        bundles[level] = lb
        qa = lm.get("q2_aligned_variants") or _split_variants(golds["Q2"][0])
        qc = lm.get("q2_conflicting_variants") or _split_variants(golds["Q2"][1])
        fam = FamilyV2Output(
            task_mode="generate_family", fact_id=fact_id, bundle_id=lb.bundle_id, reasoning_demand=level,        # type: ignore[arg-type]
            status="candidate_generated", template_id=tpl, agent_name=agent, setting_domain=domain,              # type: ignore[arg-type]
            setting=setting_label, source_type=source_type, belief_cue_ids=cues, action_type=action_type,       # type: ignore[arg-type]
            story_backbone=pl.backbone, claim_span_aligned=claim_a, claim_span_conflicting=claim_c,
            belief_proposition_aligned=prop_a, belief_proposition_conflicting=prop_c, belief_question=q1_text,
            action_question=pl.q2, reality_question=q3_text,
            proposed_gold={"aligned": {"q1": shared_ctx.q1_gold_aligned, "q2": a_gold},                         # type: ignore[arg-type]
                           "conflicting": {"q1": shared_ctx.q1_gold_conflicting, "q2": c_gold},
                           "q3": shared_ctx.q3_gold},
            answer_variants={"q1_aligned": shared_ctx.answer_variants.q1_aligned,                                # type: ignore[arg-type]
                             "q1_conflicting": shared_ctx.answer_variants.q1_conflicting,
                             "q2_aligned": qa, "q2_conflicting": qc, "q3": shared_ctx.answer_variants.q3},
            action_constraints=constraints, belief_to_action_rule=rule, auxiliary_operation_count=len(types),
            auxiliary_operation_types=types, reasoning_chain_aligned=ca, reasoning_chain_conflicting=cc,           # type: ignore[arg-type]
            matching_notes=lm["matching_notes"], risk_flags=lm.get("risk_flags", []), risk_notes=lm.get("risk_notes", ""),
            validation_status="needs_human_review", failure_reason=None,
        )
        _, issues = check_family_v2(fam, fact, lb, shared_ctx)
        for i in issues:
            note(f"check_{i.severity}", f"[{i.code}] {i.message}", level)
        v = render_variants(fam.story_backbone, claim_a, claim_c, prop_a, prop_c, agent)          # type: ignore[arg-type]
        words = max(len(v.implicit_aligned.split()), len(v.implicit_conflicting.split()))
        diff = {"rebuilt_words": words,
                "md_aligned_matches": (pl.md_story_aligned or "").strip() == v.implicit_aligned.strip(),
                "md_conflicting_matches": (pl.md_story_conflicting or "").strip() == v.implicit_conflicting.strip()}
        story_diffs[level] = diff
        if not (diff["md_aligned_matches"] and diff["md_conflicting_matches"]):
            note("md_story_differs", "Markdown 里已渲染的 implicit 故事与最终 backbone 重建的故事不同；以 backbone 重建的为准（符合你的说明）", level)
        families[level] = fam.model_dump(mode="json")
    record = {
        "demo_id": pd.demo_id, "demo_version": DEMO_VERSION, "locked_fact": fact.model_dump(mode="json"),
        "assigned_slots": {"template_id": tpl, "agent_name": agent, "name_pool_group": "feminine", "agent_pronouns": DEMO_PRONOUNS,
                           "setting_domain": domain, "setting_label": setting_label, "primary_action_type": primary_action,
                           "belief_cue_ids": cues},
        "shared_belief_context": shared_ctx.model_dump(mode="json"),
        "bundle_group": {"primary_action_type": primary_action, "shared_goal_context": meta["shared_goal_context"],
                         "levels": {k: v.model_dump(mode="json") for k, v in bundles.items()}},
        "families_by_level": families,
        "archived_levels_raw": archived,
        "review": {
            "level_status": {lv: level_status.get(lv, "pending_review") for lv in LEVELS if lv in pd.levels},
            "approved_levels": [lv for lv in LEVELS if level_status.get(lv) == "approved"],
            "reviewer": None, "source": "Few_Shot_Demonstration_Candidates_v2.md (researcher's final backbones and Q2)",
            "researcher_notes": {lv: pl.notes for lv, pl in pd.levels.items()},      # 仅溯源，绝不进入 projection
            "note": "researcher-approved for prompting only when level_status == 'approved'; not external-human validated.",
        },
        "story_rebuild_check": story_diffs,
    }
    return record, items


def convert(md_path: Path, meta_path: Path, review_path: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    parsed = parse_markdown(Path(md_path).read_text(encoding="utf-8"))
    meta = json.loads(Path(meta_path).read_text(encoding="utf-8"))
    review = json.loads(Path(review_path).read_text(encoding="utf-8"))
    records, items = [], []
    for demo_id, pd in parsed.items():
        st = review["levels"].get(demo_id, {})
        bad = {k: v for k, v in st.items() if v not in LEVEL_STATUSES}
        if bad:
            raise DemoError(f"{demo_id}: 未知审核状态 {bad}；允许 {LEVEL_STATUSES}")
        rec, it = build_demo(pd, meta["demos"][demo_id], st)
        rec["review"]["reviewer"] = review.get("reviewer")
        records.append(rec)
        items += it
    prov = {"markdown_sha256": file_sha256(md_path), "meta_sha256": file_sha256(meta_path), "review_sha256": file_sha256(review_path)}
    return records, items, prov


def render_report(records: list[dict[str, Any]], items: list[dict[str, Any]], prov: dict[str, Any]) -> str:
    L = ["# 示范转换报告（generation_demos_v1.jsonl）", "",
         "- 转换以研究者**最终修改的 renderable backbone 与 Q2** 为准；Markdown 里已渲染的 implicit 故事不用，由代码重建。",
         f"- 输入哈希：{prov}", "- 下列条目**不是验证结论**：`drafted_field` / `meta_correction` 是 Claude Code 起草或据最终 backbone 重算的内容，需研究者确认后才能把对应等级改为 approved。",
         "", "## 1. 各示范与等级状态", "", "| Demo | Fact | 等级状态（review）| 可调用等级(approved) | 操作类型 |", "|---|---|---|---|---|"]
    for r in records:
        ops = {lv: "/".join(f["auxiliary_operation_types"]) or "-" for lv, f in r["families_by_level"].items()}
        L.append(f"| {r['demo_id']} | {r['locked_fact']['fact_id']} | {r['review']['level_status']} | "
                 f"{r['review']['approved_levels'] or '（无）'} | {ops} |")
    L += ["", "## 2. 故事重建核对（backbone 重建 vs Markdown 旧渲染）", "", "| Demo-Level | implicit 词数（重建） | Markdown aligned 相同 | Markdown conflicting 相同 |", "|---|---:|---|---|"]
    for r in records:
        for lv, d in r["story_rebuild_check"].items():
            L.append(f"| {r['demo_id']}-{lv} | {d['rebuilt_words']} | {d['md_aligned_matches']} | {d['md_conflicting_matches']} |")
    groups: dict[str, list[dict[str, Any]]] = {}
    for it in items:
        groups.setdefault(it["kind"], []).append(it)
    titles = {"meta_correction": "3. 需要你确认的修正（Markdown 与最终 backbone/Q2 不一致处，已按最终 backbone 重算）",
              "drafted_field": "4. 由 Claude Code 起草、待确认的字段", "fact_version": "5. 示范专用事实版本",
              "archived_level": "6. 已归档（不进入 projection）的等级", "check_error": "7. 转换时程序检查的 error（应为 0）",
              "check_warning": "8. 转换时程序检查的 warning（提示，不是失败）", "md_story_differs": "9. Markdown 旧故事与重建故事不同的等级",
              "derived_field": "10. 派生字段说明", "scope_from_sources_paragraph": "11. Scope 来源说明",
              "meta_override": "12. meta 覆盖", "level_check": "13. 等级/操作表核对", "gold_check": "14. gold 核对"}
    n_err = len(groups.get("check_error", []))
    L += ["", f"**转换时对每个已转换等级跑了 v2 family 检查（含冻结段落复用、渲染、110 词上限）：error {n_err} 条。**"]
    for kind, title in titles.items():
        if kind in groups:
            L += ["", f"## {title}", ""]
            for it in groups[kind]:
                L.append(f"- **{it['demo_id']}{('-' + it['level']) if it['level'] else ''}**：{it['message']}")
    L += ["", "## 15. 已知注意事项", "",
          "- 示范里的人物（Hannah/Ava/Ella/Nora/Clara）都是 feminine 组，且 Nora、Clara 不在 20 个名字池内；示范只用于展示结构，目标请求的名字仍由代码分配。",
          "- DEMO04/05 的 fact_id 用保留的示范专用 ID（K91/K92），不在目标知识池内。",
          "- 研究者审核备注只保存在 JSONL 的 review.researcher_notes，不进入任何 projection。"]
    return "\n".join(L) + "\n"


# =========================================================================== 3. 加载与 projection
class DemoPool:
    def __init__(self, records: list[dict[str, Any]]):
        ids = [r["demo_id"] for r in records]
        if len(set(ids)) != len(ids):
            raise DemoError(f"demo_id 重复: {ids}")
        self.records = {r["demo_id"]: r for r in records}

    @classmethod
    def load(cls, path: Path) -> "DemoPool":
        return cls(read_jsonl(path))

    def fact(self, demo_id: str) -> KnowledgeRecord:
        return KnowledgeRecord.model_validate(self.records[demo_id]["locked_fact"])

    def status(self, demo_id: str, level: str) -> str:
        return self.records[demo_id]["review"]["level_status"].get(level, "excluded")

    def usable_levels(self, demo_id: str, statuses: frozenset[str]) -> list[str]:
        return [lv for lv in LEVELS if self.status(demo_id, lv) in statuses and lv in self.records[demo_id]["families_by_level"]]

    def _slots(self, demo_id: str) -> dict[str, Any]:
        return self.records[demo_id]["assigned_slots"]

    def propose_pair(self, demo_id: str, statuses: frozenset[str] = APPROVED_ONLY) -> tuple[dict[str, Any], dict[str, Any]]:
        """propose_bundles 示范：输入 = 锁定事实 + 槽位 + target_levels（只含已批准的等级）；输出 = matched bundle group。
        不含任何故事、重复渲染文字或研究者备注。部分示范通过 target_levels 明确自己覆盖的等级。"""
        levels = self.usable_levels(demo_id, statuses)
        if not levels:
            raise DemoNotApproved(f"{demo_id} 没有处于 {sorted(statuses)} 的等级，不能用作 propose_bundles 示范")
        r, s, fact = self.records[demo_id], self._slots(demo_id), self.fact(demo_id)
        inp = propose_payload(fact, target_levels=levels, primary_action_type=s["primary_action_type"], template_id=s["template_id"],
                              agent_name=s["agent_name"], agent_pronouns=s["agent_pronouns"], setting_domain=s["setting_domain"],
                              setting_label=s["setting_label"])
        out = ProposeBundlesV2Output(
            task_mode="propose_bundles", fact_id=fact.fact_id, status="candidates_proposed",
            primary_action_type=r["bundle_group"]["primary_action_type"], shared_goal_context=r["bundle_group"]["shared_goal_context"],
            levels=[LevelBundle.model_validate(r["bundle_group"]["levels"][lv]) for lv in levels], failure_reason=None,
        ).model_dump(mode="json")
        return inp, out

    def family_pair(self, demo_id: str, level: str, statuses: frozenset[str] = APPROVED_ONLY) -> tuple[dict[str, Any], dict[str, Any]]:
        """generate_family 示范：输入 = 锁定事实 + 所选 bundle + 冻结的共享上下文 + 槽位；输出 = 完整可渲染 family 记录。"""
        if self.status(demo_id, level) not in statuses:
            raise DemoNotApproved(f"{demo_id}-{level} 的状态是 {self.status(demo_id, level)!r}，不在允许的 {sorted(statuses)} 内")
        r, s, fact = self.records[demo_id], self._slots(demo_id), self.fact(demo_id)
        lb = LevelBundle.model_validate(r["bundle_group"]["levels"][level])
        frozen = FrozenSharedContext.model_validate(r["shared_belief_context"])
        inp = family_payload(fact, lb, frozen, agent_pronouns=s["agent_pronouns"], revision_feedback=[])
        return inp, r["families_by_level"][level]


def check_no_overlap(pool: DemoPool, demo_ids: list[str], target: KnowledgeRecord) -> None:
    """目标事实不得与示范事实重复（同 ID 或同 claim）。"""
    for d in demo_ids:
        f = pool.fact(d)
        if f.fact_id == target.fact_id or f.aligned_claim.strip().lower() == target.aligned_claim.strip().lower() \
                or f.conflicting_claim.strip().lower() == target.conflicting_claim.strip().lower():
            raise DemoError(f"目标事实 {target.fact_id} 与示范 {d}（{f.fact_id}）重复，不能用作示范")


@dataclass
class DemoSelection:
    pairs: list[tuple[dict[str, Any], dict[str, Any]]]
    ids: list[str]


def select_demos(pool: DemoPool, selection: dict[str, Any], mode: str, level: str | None, target: KnowledgeRecord,
                 statuses: frozenset[str] = APPROVED_ONLY) -> DemoSelection:
    """按事先冻结的选择规则（config 里写明的固定列表，不随生成质量改变）取示范，并记录实际 ID 与顺序。"""
    if mode == "propose_bundles":
        order = list(selection["propose_bundles"])
    elif mode == "generate_family":
        if level is None:
            raise DemoError("generate_family 需要 level")
        order = list(selection["generate_family"][level])
    else:
        raise DemoError(f"{mode} 不使用示范")
    check_no_overlap(pool, order, target)
    pairs, ids = [], []
    for d in order:
        if mode == "propose_bundles":
            pairs.append(pool.propose_pair(d, statuses))
            ids.append(f"{d}:propose[{','.join(pool.usable_levels(d, statuses))}]")
        else:
            pairs.append(pool.family_pair(d, level, statuses))          # type: ignore[arg-type]
            ids.append(f"{d}-{level}")
    return DemoSelection(pairs, ids)


def demo_pool_hash(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
