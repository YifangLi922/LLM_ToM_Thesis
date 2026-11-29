"""示范库（v2）：canonical 示范池 → 校验 → 两种 few-shot projection → 加载 / 固定选择。

数据流（计划 §4）：
  new_generation_demos_v1.jsonl   研究者核查过的 canonical 示范池（唯一来源；本代码从不修改它）
        │  build_fewshot_demos.py：逐项校验 + 机械映射（不改任何题目内容）
        ▼
  fewshot_propose_bundles_v1.jsonl   一行一个示范知识组：{input, output} = 真实 propose_bundles 请求/返回的同形状记录
  fewshot_generate_family_v1.jsonl   一行一个（示范, 等级）：{input, output} = 真实 generate_family 请求/返回的同形状记录
  fewshot_manifest_v1.json           来源哈希、各示范的 approved / excluded 等级、投影文件哈希
  流水线（pipeline_v2）读取的就是这两个 projection 文件——即**真正发给模型的示范**；只有研究者在 canonical 池里
  标为 approved 的等级会被导出，其余等级根本不在文件里。

原则：
  * 两种 projection 是同一批 canonical 记录的两个视图，不是各自手工维护的题库；
  * 输入由与真实请求相同的 payload 构造函数生成（prompts_v2），输出用 v2 的 strict schema 校验，保证形状一致；
  * 研究者审核备注、word_counts、provenance 等只用于校验/溯源，**不进入任何 projection 的 input/output**；
  * 部分示范（只有部分等级）通过 input.target_levels 明确声明自己覆盖的等级，不会让模型误以为缺级 = 无效。
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from core.common import file_sha256, read_jsonl, write_jsonl
from generation.prompts_v2 import family_payload, propose_payload
from core.render_pairs import BELIEF_TOKEN, CLAIM_TOKEN, render_variants
from core.sampling import PRONOUNS
from core.schemas import KnowledgeRecord
from generation.schemas_v2 import (
    FamilyV2Output, FrozenSharedContext, LEVELS, LevelBundle, ProposeBundlesV2Output, SharedAnswerVariants,
)
from generation.validate_v2 import check_family_v2, check_level_bundle

PROJECTION_VERSION = "fewshot-projection-v1"
DEMO_FACT_STATUS = "demonstration_only"
# 这些词出现在 matching_notes / risk_notes 里，说明它在讲“编辑过程”而不是任务本身（这些文字会原样发给模型，所以提示研究者核对）
PROCESS_WORDS = re.compile(r"\b(researcher|markdown|retained|removed|as requested|user[\u2019']?s|historical|not selected|excluded)\b", re.IGNORECASE)
NAME_POOL = {"James", "Oliver", "Daniel", "Henry", "Thomas", "Lucas", "Ethan", "Noah", "Benjamin", "Jack",
             "Olivia", "Amelia", "Sophia", "Charlotte", "Grace", "Hannah", "Lily", "Ava", "Ella", "Mia"}


class DemoError(ValueError):
    pass


class DemoNotApproved(DemoError):
    """请求的示范 / 等级不在 projection 里（即不是 approved）。"""


# =========================================================================== 1. canonical → 内部模型
def load_canonical(path: Path) -> list[dict[str, Any]]:
    rows = read_jsonl(path)
    ids = [r.get("demo_id") for r in rows]
    if len(set(ids)) != len(ids):
        raise DemoError(f"demo_id 重复: {ids}")
    return rows


def approved_levels(rec: dict[str, Any]) -> list[str]:
    return [lv for lv in LEVELS if lv in rec["review"]["approved_levels"]]


def level_bundle_from_canonical(b: dict[str, Any]) -> LevelBundle:
    """canonical 的 bundle 字段与 v2 LevelBundle 一一对应（status 为 candidate_proposed），只补 failure_reason=null。"""
    return LevelBundle.model_validate({**b, "failure_reason": None})


def family_from_canonical(f: dict[str, Any]) -> FamilyV2Output:
    """canonical family → generate_family 的真实输出形状：selected_bundle_id→bundle_id、setting_label→setting；
    补 task_mode / validation_status / failure_reason；family_id 与 name_pool_group 由代码持有，不属于模型输出。"""
    d = {k: v for k, v in f.items() if k not in ("family_id", "name_pool_group", "selected_bundle_id", "setting_label", "status")}
    d.update(task_mode="generate_family", status=f["status"], bundle_id=f["selected_bundle_id"], setting=f["setting_label"],
             validation_status="needs_human_review", failure_reason=None)
    return FamilyV2Output.model_validate(d)


def frozen_from_canonical(rec: dict[str, Any]) -> FrozenSharedContext:
    """示范里的“冻结共享上下文”：backbone 取自 shared_belief_context；其余共享字段取自 slots 与（各级一致的）family 字段。"""
    s = rec["assigned_slots"]
    lv = approved_levels(rec)[0]
    f = rec["families_by_level"][lv]
    return FrozenSharedContext(
        context_id=f"{rec['demo_id']}-SC", fact_id=rec["locked_fact"]["fact_id"], template_id=s["template_id"], agent_name=s["agent_name"],
        name_pool_group=s["name_pool_group"], setting_domain=s["setting_domain"], setting=s["setting_label"],
        source_type=s["source_type"], belief_cue_ids=s["belief_cue_ids"], backbone=rec["shared_belief_context"],
        claim_span_aligned=f["claim_span_aligned"], claim_span_conflicting=f["claim_span_conflicting"],
        belief_proposition_aligned=f["belief_proposition_aligned"], belief_proposition_conflicting=f["belief_proposition_conflicting"],
        belief_question=f["belief_question"], reality_question=f["reality_question"], q1_gold_aligned=f["proposed_gold"]["aligned"]["q1"],
        q1_gold_conflicting=f["proposed_gold"]["conflicting"]["q1"], q3_gold=f["proposed_gold"]["q3"],
        answer_variants=SharedAnswerVariants(q1_aligned=f["answer_variants"]["q1_aligned"], q1_conflicting=f["answer_variants"]["q1_conflicting"],
                                             q3=f["answer_variants"]["q3"]),
        risk_flags=[], risk_notes="",
    )


def demo_fact(rec: dict[str, Any]) -> KnowledgeRecord:
    return KnowledgeRecord.model_validate(rec["locked_fact"])


def pronouns(rec: dict[str, Any]) -> str:
    return PRONOUNS[rec["assigned_slots"]["name_pool_group"]]


# =========================================================================== 2. 校验
def _n(s: str) -> str:
    return re.sub(r"\s+", " ", s.strip().rstrip(".").lower())


def check_canonical(rec: dict[str, Any]) -> list[dict[str, str]]:
    """逐项校验一个示范组。返回条目 {demo_id, level, severity(error|warning), code, message}；error 会阻止导出。"""
    items: list[dict[str, str]] = []
    did = rec["demo_id"]

    def add(sev: str, code: str, msg: str, level: str | None = None) -> None:
        items.append({"demo_id": did, "level": level or "", "severity": sev, "code": code, "message": msg})

    fact_id = rec["locked_fact"]["fact_id"]
    rv, bg, fams, slots = rec["review"], rec["bundle_group"], rec["families_by_level"], rec["assigned_slots"]
    appr, excl = approved_levels(rec), list(rv.get("excluded_levels", []))
    # ---- 等级一致性
    if sorted(appr) != sorted(bg["target_levels"]) or list(bg["bundles_by_level"]) != appr:
        add("error", "levels_inconsistent", f"approved_levels={appr}、bundle_group.target_levels={bg['target_levels']}、bundles_by_level={list(bg['bundles_by_level'])} 不一致")
    if list(fams) != appr:
        add("error", "families_levels_inconsistent", f"families_by_level 的等级 {list(fams)} 与 approved_levels {appr} 不一致")
    if set(appr) & set(excl) or set(appr) | set(excl) != set(LEVELS):
        add("error", "approved_excluded_partition", f"approved {appr} 与 excluded {excl} 没有恰好划分 D0/D1/D2")
    if rv.get("independent_validation_status") != "not_performed":
        add("warning", "validation_status_claim", f"independent_validation_status={rv.get('independent_validation_status')!r}")
    if bg["fact_id"] != fact_id:
        add("error", "fact_id_mismatch", f"bundle_group.fact_id={bg['fact_id']!r} ≠ locked_fact.fact_id={fact_id!r}")
    # ---- 锁定事实与 claim
    lf = rec["locked_fact"]
    try:
        demo_fact(rec)
    except Exception as e:      # noqa: BLE001
        add("error", "locked_fact_invalid", str(e)[:300])
    if lf["fact_status"] != DEMO_FACT_STATUS:
        add("warning", "fact_status", f"fact_status={lf['fact_status']!r}（预期 {DEMO_FACT_STATUS!r}）")
    # ---- 共享上下文
    ctx = rec["shared_belief_context"]
    if ctx.count(CLAIM_TOKEN) != 1 or ctx.count(BELIEF_TOKEN) != 1 or not ctx.endswith(BELIEF_TOKEN):
        add("error", "shared_context_form", "shared_belief_context 必须恰好含一个 {{CLAIM_SPAN}} 和一个 {{BELIEF_INSERTION}}，且以后者结尾")
    shared_keys = ["claim_span_aligned", "claim_span_conflicting", "belief_proposition_aligned", "belief_proposition_conflicting",
                   "belief_question", "reality_question", "template_id", "agent_name", "name_pool_group", "setting_domain",
                   "setting_label", "source_type", "belief_cue_ids", "fact_id"]
    first = next(iter(fams.values()), None)
    for lv, f in fams.items():
        if not f["story_backbone"].startswith(ctx):
            add("error", "backbone_not_prefixed", "story_backbone 没有逐字以共享上下文开头", lv)
        for k in shared_keys:
            if f[k] != first[k]:
                add("error", "shared_field_differs", f"{k} 与首个等级不一致：{f[k]!r} ≠ {first[k]!r}", lv)
        for k in ("template_id", "agent_name", "name_pool_group", "setting_domain", "setting_label", "source_type", "belief_cue_ids"):
            if f[k] != slots[k]:
                add("error", "slot_mismatch", f"family.{k}={f[k]!r} ≠ assigned_slots.{k}={slots[k]!r}", lv)
        if f["fact_id"] != fact_id:
            add("error", "fact_id_mismatch", f"family.fact_id={f['fact_id']!r}", lv)
        g, g0 = f["proposed_gold"], first["proposed_gold"]
        if (g["aligned"]["q1"], g["conflicting"]["q1"], g["q3"]) != (g0["aligned"]["q1"], g0["conflicting"]["q1"], g0["q3"]):
            add("error", "shared_gold_differs", "Q1/Q3 gold 在各等级之间不一致", lv)
        for k in ("q1_aligned", "q1_conflicting", "q3"):
            if f["answer_variants"][k] != first["answer_variants"][k]:
                add("error", "shared_variants_differ", f"answer_variants.{k} 在各等级之间不一致", lv)
        if _n(f["claim_span_aligned"]) != _n(lf["aligned_claim"]) or _n(f["claim_span_conflicting"]) != _n(lf["conflicting_claim"]):
            add("error", "claim_span_not_locked", "claim span 与 locked_fact 的 aligned/conflicting claim 不一致", lv)
        if _n(g["q3"]) != _n(lf["world_gold"]) and _n(g["q3"]) not in {_n(x) for x in lf["pretest_accepted_answers"]}:
            add("warning", "q3_vs_world_gold", f"Q3 gold {g['q3']!r} 与 world_gold {lf['world_gold']!r} 文字不同", lv)
    # ---- 每个等级：bundle ↔ family 保真，再跑 v2 检查
    try:
        frozen = frozen_from_canonical(rec)
        fact = demo_fact(rec)
    except Exception as e:      # noqa: BLE001
        add("error", "cannot_build_frozen_context", str(e)[:300])
        return items
    for lv in appr:
        b, f = bg["bundles_by_level"].get(lv), fams.get(lv)
        if b is None or f is None:
            continue
        if b["status"] != "candidate_proposed" or f["status"] != "candidate_generated":
            add("error", "status", f"bundle.status={b['status']!r} / family.status={f['status']!r}", lv)
        if f["selected_bundle_id"] != b["bundle_id"]:
            add("error", "bundle_id_mismatch", f"selected_bundle_id={f['selected_bundle_id']!r} ≠ bundle_id={b['bundle_id']!r}", lv)
        for k in ("reasoning_demand", "action_type", "auxiliary_operation_count", "auxiliary_operation_types", "reasoning_chain_aligned",
                  "reasoning_chain_conflicting", "belief_to_action_rule"):
            if f[k] != b[k]:
                add("error" if k != "belief_to_action_rule" else "warning", "bundle_family_differs", f"{k} 在 bundle 与 family 之间不同", lv)
        for k in ("matching_notes", "risk_flags", "risk_notes"):
            if f[k] != b[k]:
                add("error", "bundle_family_differs", f"{k} 在 bundle 与 family 之间不同（不同阶段发给模型的示范内容必须一致）", lv)
        if b["reasoning_demand"] != lv or f["reasoning_demand"] != lv:
            add("error", "level_field", f"reasoning_demand 与所在等级 {lv} 不一致", lv)
        if _n(f["action_question"]) != _n(b["action_question"]):
            add("error", "action_question_differs", "bundle 与 family 的 Q2 措辞不同", lv)
        for br, k in (("aligned", "aligned_action_gold"), ("conflicting", "conflicting_action_gold")):
            if _n(f["proposed_gold"][br]["q2"]) != _n(b[k]):
                add("error", "q2_gold_differs", f"{br} Q2 gold：family {f['proposed_gold'][br]['q2']!r} ≠ bundle {b[k]!r}", lv)
        for fld in ("matching_notes", "risk_notes"):
            m = PROCESS_WORDS.search(b[fld]) or PROCESS_WORDS.search(f[fld])
            if m:
                add("warning", "process_commentary_in_notes",
                    f"{fld} 含 {m.group(0)!r}，像是在说明编辑/审核过程而不是任务本身（会原样发给模型）：{(b[fld] if PROCESS_WORDS.search(b[fld]) else f[fld])!r}", lv)
        if not b["bundle_id"].endswith(f"-{lv}-B1"):
            add("warning", "bundle_id_pattern", f"bundle_id={b['bundle_id']!r} 不是 <id>-{lv}-B1 形式", lv)
        try:
            lb, fam = level_bundle_from_canonical(b), family_from_canonical(f)
        except Exception as e:      # noqa: BLE001
            add("error", "schema_invalid", str(e)[:400], lv)
            continue
        for i in check_level_bundle(lb, fact, primary_action_type=slots["primary_action_type"]):
            add(i.severity, "bundle_" + i.code, i.message, lv)
        variants, issues = check_family_v2(fam, fact, lb, frozen)
        for i in issues:
            add(i.severity, "family_" + i.code, i.message, lv)
        if variants is not None:
            wc = {c: len(getattr(variants, c).split()) for c in ("implicit_aligned", "explicit_aligned", "implicit_conflicting", "explicit_conflicting")}
            if wc != rv.get("word_counts", {}).get(lv):
                add("warning", "word_counts_differ", f"review.word_counts={rv.get('word_counts', {}).get(lv)} 与重新渲染的 {wc} 不同", lv)
            if (min(wc["implicit_aligned"], wc["implicit_conflicting"]) < 70) != (lv in rv.get("implicit_length_warnings", [])):
                add("warning", "length_warning_flag", f"implicit 少于 70 词的情况与 review.implicit_length_warnings 不一致（词数 {wc}）", lv)
    # ---- 人名池例外标记
    if (slots["agent_name"] not in NAME_POOL) != bool(rv.get("name_pool_exception")):
        add("warning", "name_pool_exception_flag", f"agent_name={slots['agent_name']!r}，name_pool_exception={rv.get('name_pool_exception')}")
    if slots["name_pool_group"] not in ("masculine", "feminine"):
        add("error", "name_pool_group", f"name_pool_group={slots['name_pool_group']!r}")
    return items


# =========================================================================== 3. 两种 projection
def project_propose(rec: dict[str, Any]) -> dict[str, Any]:
    """propose_bundles 示范：输入 = 锁定事实 + 槽位 + target_levels（仅已批准等级）；输出 = matched bundle group。
    不含故事、渲染文字、审核备注。"""
    s, levels = rec["assigned_slots"], approved_levels(rec)
    inp = propose_payload(demo_fact(rec), target_levels=levels, primary_action_type=s["primary_action_type"], template_id=s["template_id"],
                          agent_name=s["agent_name"], agent_pronouns=pronouns(rec), setting_domain=s["setting_domain"],
                          setting_label=s["setting_label"])
    out = ProposeBundlesV2Output(
        task_mode="propose_bundles", fact_id=rec["locked_fact"]["fact_id"], status="candidates_proposed",
        primary_action_type=rec["bundle_group"]["primary_action_type"], shared_goal_context=rec["bundle_group"]["shared_goal"],
        levels=[level_bundle_from_canonical(rec["bundle_group"]["bundles_by_level"][lv]) for lv in levels], failure_reason=None,
    ).model_dump(mode="json")
    return {"demo_id": rec["demo_id"], "mode": "propose_bundles", "target_levels": levels, "input": inp, "output": out}


def project_family(rec: dict[str, Any], level: str) -> dict[str, Any]:
    """generate_family 示范：输入 = 锁定事实 + 所选 bundle + 冻结的共享上下文 + 槽位；输出 = 完整可渲染 family 记录。"""
    lb = level_bundle_from_canonical(rec["bundle_group"]["bundles_by_level"][level])
    inp = family_payload(demo_fact(rec), lb, frozen_from_canonical(rec), agent_pronouns=pronouns(rec), revision_feedback=[])
    out = family_from_canonical(rec["families_by_level"][level]).model_dump(mode="json")
    return {"demo_id": rec["demo_id"], "mode": "generate_family", "level": level, "input": inp, "output": out}


def build_projections(records: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    propose = [project_propose(r) for r in records]
    family = [project_family(r, lv) for r in records for lv in approved_levels(r)]
    return propose, family


def render_review_sheet(records: list[dict[str, Any]], items: list[dict[str, str]], manifest: dict[str, Any]) -> str:
    """给研究者核对用的可读报告（不是发给模型的内容）：状态、校验条目、每个示范每个等级的故事与答案。"""
    L = ["# few-shot 示范转换报告（final v1）", "",
         f"- canonical 来源：`{manifest['source_file']}`（sha256 `{manifest['source_sha256'][:16]}…`，本代码从不修改）",
         f"- 导出：{manifest['n_propose']} 条 propose_bundles 示范 + {manifest['n_family']} 条 generate_family 示范（只含 approved 等级）",
         "- 这些是 researcher-approved for prompting 的示范，**不是**外部人工验证；题目内容没有被改动，只做字段映射和一致性校验。", "",
         "## 1. 各示范与等级", "", "| Demo | fact_id | approved | excluded（不导出） | primary action | 模板 | 人物 |", "|---|---|---|---|---|---|---|"]
    for r in records:
        s = r["assigned_slots"]
        L.append(f"| {r['demo_id']} | {r['locked_fact']['fact_id']} | {approved_levels(r)} | {r['review'].get('excluded_levels')} | "
                 f"{s['primary_action_type']} | {s['template_id']} | {s['agent_name']} |")
    for sev, title in (("error", "2. 校验 error（应为 0）"), ("warning", "3. 校验 warning（提示你核对，不是失败）")):
        sel = [i for i in items if i["severity"] == sev]
        L += ["", f"## {title}", ""] + ([f"- **{i['demo_id']}{('-' + i['level']) if i['level'] else ''}** [{i['code']}] {i['message']}" for i in sel] or ["（无）"])
    L += ["", "## 4. 逐级内容（由 backbone 经确定性渲染得到；explicit = 在 claim 句后插入固定句）", ""]
    for r in records:
        fact = demo_fact(r)
        L.append(f"### {r['demo_id']}（{fact.fact_id}；{r['assigned_slots']['template_id']}；{r['assigned_slots']['agent_name']}）")
        for lv in approved_levels(r):
            f, b = r["families_by_level"][lv], r["bundle_group"]["bundles_by_level"][lv]
            v = render_variants(f["story_backbone"], f["claim_span_aligned"], f["claim_span_conflicting"], f["belief_proposition_aligned"],
                                f["belief_proposition_conflicting"], f["agent_name"])
            g = f["proposed_gold"]
            L += ["", f"**{lv}** · {f['action_type']} · 操作 {f['auxiliary_operation_types'] or '无'} · risk {f['risk_flags']}", "",
                  f"- implicit aligned（{len(v.implicit_aligned.split())} 词）：{v.implicit_aligned}",
                  f"- implicit conflicting（{len(v.implicit_conflicting.split())} 词）：{v.implicit_conflicting}",
                  f"- explicit 插入句：{f['agent_name']} believes that {f['belief_proposition_aligned']}. ｜ … {f['belief_proposition_conflicting']}.",
                  f"- Q1：{f['belief_question']} → {g['aligned']['q1']} ｜ {g['conflicting']['q1']}",
                  f"- Q2：{f['action_question']} → **{g['aligned']['q2']}** ｜ **{g['conflicting']['q2']}**",
                  f"- Q3：{f['reality_question']} → {g['q3']}"]
            for br in ("aligned", "conflicting"):
                for k, st in enumerate(f[f"reasoning_chain_{br}"], 1):
                    L.append(f"- 操作链 {br} #{k} {st['operation_type']}：{st['input']} → {st['output']}")
        L.append("")
    return "\n".join(L) + "\n"


def make_manifest(source: Path, propose_path: Path, family_path: Path, records: list[dict[str, Any]], n_propose: int, n_family: int) -> dict[str, Any]:
    return {
        "projection_version": PROJECTION_VERSION, "source_file": source.name, "source_sha256": file_sha256(source),
        "projection_sha256": {propose_path.name: file_sha256(propose_path), family_path.name: file_sha256(family_path)},
        "n_propose": n_propose, "n_family": n_family,
        "demos": {r["demo_id"]: {"approved_levels": approved_levels(r), "excluded_levels": r["review"].get("excluded_levels", []),
                                "fact_id": r["locked_fact"]["fact_id"]} for r in records},
        "independent_validation": "not performed; researcher-approved for prompting only",
    }


# =========================================================================== 4. 加载 / 选择（流水线用）
class DemoPool:
    """读取**导出的 projection 文件**（即真正发给模型的示范）。只含 approved 等级。"""

    def __init__(self, propose_rows: list[dict[str, Any]], family_rows: list[dict[str, Any]]):
        self.propose = {r["demo_id"]: r for r in propose_rows}
        self.family = {(r["demo_id"], r["level"]): r for r in family_rows}
        if len(self.propose) != len(propose_rows) or len(self.family) != len(family_rows):
            raise DemoError("projection 里有重复的 demo_id / (demo_id, level)")

    @classmethod
    def load(cls, demo_dir: Path) -> "DemoPool":
        return cls(read_jsonl(Path(demo_dir) / "fewshot_propose_bundles_v1.jsonl"), read_jsonl(Path(demo_dir) / "fewshot_generate_family_v1.jsonl"))

    @property
    def demo_ids(self) -> list[str]:
        return list(self.propose)

    def usable_levels(self, demo_id: str) -> list[str]:
        return [lv for lv in LEVELS if (demo_id, lv) in self.family]

    def fact(self, demo_id: str) -> KnowledgeRecord:
        row = self.propose.get(demo_id)
        if row is None:
            raise DemoNotApproved(f"{demo_id} 不在 projection 里")
        return KnowledgeRecord.model_validate({**row["input"]["fact_record"], "fact_status": DEMO_FACT_STATUS})

    def propose_pair(self, demo_id: str) -> tuple[dict[str, Any], dict[str, Any]]:
        row = self.propose.get(demo_id)
        if row is None:
            raise DemoNotApproved(f"{demo_id} 没有 propose_bundles 示范")
        return row["input"], row["output"]

    def family_pair(self, demo_id: str, level: str) -> tuple[dict[str, Any], dict[str, Any]]:
        row = self.family.get((demo_id, level))
        if row is None:
            raise DemoNotApproved(f"{demo_id}-{level} 不是 approved 等级（没有出现在 projection 里）")
        return row["input"], row["output"]


def check_no_overlap(pool: DemoPool, demo_ids: list[str], target: KnowledgeRecord) -> None:
    """目标事实不得与示范事实重复（同 ID 或同 claim）。"""
    for d in demo_ids:
        f = pool.fact(d)
        if f.fact_id == target.fact_id or _n(f.aligned_claim) == _n(target.aligned_claim) or _n(f.conflicting_claim) == _n(target.conflicting_claim):
            raise DemoError(f"目标事实 {target.fact_id} 与示范 {d}（{f.fact_id}）重复，不能用作示范")


@dataclass
class DemoSelection:
    pairs: list[tuple[dict[str, Any], dict[str, Any]]]
    ids: list[str]


def select_demos(pool: DemoPool, selection: dict[str, Any], mode: str, level: str | None, target: KnowledgeRecord) -> DemoSelection:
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
            pairs.append(pool.propose_pair(d))
            ids.append(f"{d}:propose[{','.join(pool.propose[d]['target_levels'])}]")
        else:
            pairs.append(pool.family_pair(d, level))      # type: ignore[arg-type]
            ids.append(f"{d}-{level}")
    return DemoSelection(pairs, ids)


def demo_files_hash(demo_dir: Path) -> str:
    h = hashlib.sha256()
    for n in ("fewshot_propose_bundles_v1.jsonl", "fewshot_generate_family_v1.jsonl"):
        h.update((Path(demo_dir) / n).read_bytes().replace(b"\r\n", b"\n"))
    return h.hexdigest()
