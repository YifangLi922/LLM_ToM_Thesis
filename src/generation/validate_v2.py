"""v2 的确定性检查（guideline v2 B4 的 "Code checks" + v2 新增项）。

返回 `list[Issue]`：severity="error" 的候选必须拒绝/重新生成（并保存原因）；severity="warning" 只提示人工审查。
**代码只能验证形状和文字上的不变量**：它无法证明某个操作确实必要、中间结果在逻辑上正确、或信念是否合理——这些留给
rubric（evaluation_rubric_v0_1.md）下的 judge 与研究者。这里也永远不会把任何东西标成 validated / human_validated。

三类检查：
  check_shared_context  —— 冻结前的“信念形成段落”：占位符、插入点在末尾、claim 忠实、不含下游任务/数字/行动；
  check_bundle_group    —— propose_bundles：D0=0 / D1=1 / D2=2 个操作，两条分支链长度与类型一致，gold 不同 …
  check_family_v2       —— generate_family：冻结段落逐字复用、选定 bundle 与 gold 未被改动、渲染与 minimal-pair、泄漏与 A8 扫描。
"""
from __future__ import annotations

import re
from collections import Counter

from core.common import answers_equivalent, contains_word, normalize_answer
from core.render_pairs import (
    BELIEF_TOKEN, CLAIM_TOKEN, MAX_STORY_WORDS, RenderError, check_backbone, insertion_point_problem,
    render_and_check, render_variants,
)
from core.schemas import Issue, KnowledgeRecord, LeakHit, Variants, err, warn
from generation.schemas_v2 import (
    EXPECTED_OP_COUNT, FamilyV2Output, FrozenSharedContext, LEVELS, LevelBundle, ProposeBundlesV2Output,
    SharedContextOutput,
)
from core.validate_candidates import (
    CLAIM_FIDELITY_ERROR, CLAIM_FIDELITY_WARN, STORY_PATTERNS, _BELIEF_WORDS, _OPPOSITE_PRONOUNS, _Q3_BAD,
    _gold_matches, _shared_text, claim_fidelity, design_tag, has_errors, is_binary_design, scan_q3_leakage,
)

SHARED_CONTEXT_WARN_WORDS = 60     # 共享段落过长会挤占下游任务的篇幅（整篇 implicit 故事硬上限 110 词）
SHARED_CONTEXT_MAX_WORDS = 75


# --------------------------------------------------------------------------- polarity（guideline A6：只提示，不拒绝）
_YN_START = re.compile(r"^\s*(is|are|was|were|does|do|did|can|could|will|would|should|has|have|had|may|might)\b", re.IGNORECASE)
_POLAR_ANSWERS = {"yes", "no", "true", "false"}
_NEG_WORDS = {"not", "no", "never", "without"}
_AUX_WORDS = {"does", "do", "did", "will", "is", "are", "can", "could", "would", "should", "has", "have", "was", "were"}


def _polarity_core(text: str) -> tuple[bool, frozenset[str]]:
    """(是否带否定, 去掉否定词和助动词后的核心词集合)。用来判断两个 gold 是否只是肯定/否定的对比（can / cannot 等）。"""
    s = normalize_answer(text).replace("can't", "can not").replace("cannot", "can not").replace("won't", "will not")
    s = re.sub(r"(\w+)n't", r" not", s)
    toks = re.findall(r"[a-z0-9]+", s)
    return any(t in _NEG_WORDS for t in toks), frozenset(t for t in toks if t not in _NEG_WORDS and t not in _AUX_WORDS)


def polarity_issues(question: str | None, gold_a: str | None, gold_c: str | None, label: str) -> list[Issue]:
    """yes/no 问句、yes/no 型答案、can/cannot 一类的肯定-否定对比。命中只是 review trigger（guideline A6 / rubric C7）。"""
    out: list[Issue] = []
    if question and _YN_START.match(question):
        out.append(warn("polarity_yes_no_question", f"{label}: 问句以助动词开头，可能是 yes/no 问题（应尽量是开放式内容型答案）"))
    for g in (gold_a, gold_c):
        if g and (normalize_answer(g) in _POLAR_ANSWERS or normalize_answer(g).startswith(("yes ", "no "))):
            out.append(warn("polarity_answer", f"{label}: gold {g!r} 是 yes/no 型答案"))
    if gold_a and gold_c:
        (na, ca), (nc, cc) = _polarity_core(gold_a), _polarity_core(gold_c)
        if na != nc and ca == cc:
            out.append(warn("polarity_contrast", f"{label}: 两个 gold 只相差肯定/否定（can/cannot、does/does not 一类的对比）"))
    return out


def _tokens(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if len(w) >= 4 or w.isdigit()}


# --------------------------------------------------------------------------- Stage 0：共享信念形成段落
_DOWNSTREAM_WORDS = re.compile(
    r"\b(later|afterwards?|next|then|tomorrow|tonight|that (?:evening|day|week)|plans? to|needs? to|wants? to|"
    r"decides? to|is about to|will)\b", re.IGNORECASE)


def check_shared_context(
    out: SharedContextOutput, fact: KnowledgeRecord, *, expected_template: str, expected_agent: str,
    expected_group: str | None, expected_domain: str, expected_setting_label: str | None = None,
) -> list[Issue]:
    if out.status != "candidate_generated":
        return [err("needs_revision", "生成模型返回 needs_revision: " + (out.failure_reason or ""))]
    issues: list[Issue] = []
    if out.fact_id != fact.fact_id:
        issues.append(err("fact_id_mismatch", f"输出的 fact_id={out.fact_id} 与请求的 {fact.fact_id} 不一致"))
    if out.template_id != expected_template:
        issues.append(err("template_mismatch", f"template_id={out.template_id}，但分配的是 {expected_template}"))
    if out.setting_domain != expected_domain:
        issues.append(err("setting_domain_mismatch", f"setting_domain={out.setting_domain}，但分配的是 {expected_domain}"))
    if expected_setting_label and (out.setting or "").strip().lower() != expected_setting_label.strip().lower():
        issues.append(err("setting_label_mismatch", f"setting={out.setting!r}，但分配的 setting_label 是 {expected_setting_label!r}"))
    if (out.agent_name or "").strip().lower() != expected_agent.strip().lower():
        issues.append(err("agent_mismatch", f"agent_name={out.agent_name!r}，但分配的是 {expected_agent!r}"))
    bb = out.shared_context_backbone or ""
    if not contains_word(bb, expected_agent):
        issues.append(err("agent_not_in_story", f"共享段落里没有出现被分配的人物名字 {expected_agent!r}"))
    pron = _OPPOSITE_PRONOUNS.get(expected_group or "")
    if pron and pron.search(_shared_text(bb)):
        issues.append(warn("pronoun_mismatch", f"{expected_agent} 的代词与分配不符（也可能指其他角色，请人工确认）"))

    # 占位符：恰好各一个，且 {{BELIEF_INSERTION}} 是整段的最后内容（下游任务由后续等级接在后面）
    issues += check_backbone(bb)
    if not has_errors(issues) and not bb.rstrip().endswith(BELIEF_TOKEN):
        issues.append(err("belief_insertion_not_last", "共享段落必须以 {{BELIEF_INSERTION}} 结尾，之后不得再有任何文字"))
    if not has_errors(issues):
        try:
            render_variants(bb, out.claim_span_aligned, out.claim_span_conflicting,
                            out.belief_proposition_aligned, out.belief_proposition_conflicting, expected_agent)
        except RenderError as e:
            issues.append(err("render_failed", str(e)))

    if not has_errors(issues):
        shared = _shared_text(bb)
        n_words = len(bb.replace(CLAIM_TOKEN, out.claim_span_conflicting).replace(BELIEF_TOKEN, "").split())
        if n_words > SHARED_CONTEXT_MAX_WORDS:
            issues.append(err("shared_context_too_long", f"共享段落 {n_words} 词，超过 {SHARED_CONTEXT_MAX_WORDS} 词；会挤占下游任务篇幅"))
        elif n_words > SHARED_CONTEXT_WARN_WORDS:
            issues.append(warn("shared_context_long", f"共享段落 {n_words} 词，偏长（建议 ≤{SHARED_CONTEXT_WARN_WORDS}）"))
        # 共享段落只应建立信念形成情境：这些是 review trigger，不是语义判断
        m = _DOWNSTREAM_WORDS.search(shared)
        if m:
            issues.append(warn("possible_downstream_task_in_shared_context",
                               f"共享段落含 {m.group(0)!r}：请确认没有写入下游任务、行动或计划"))
        if re.search(r"\d", shared):
            issues.append(warn("numbers_in_shared_context", "共享段落（claim 以外）含数字：请确认不属于任何等级的任务或中间结果"))
        if _BELIEF_WORDS.search(shared):
            issues.append(warn("implicit_belief_leakage", "共享段落含 believe/think/assume 等词：implicit 故事不应直接断言目标信念"))
        for code, rx, msg in STORY_PATTERNS:
            mm = rx.search(shared)
            if mm:
                issues.append(warn(code, f"共享段落命中 {mm.group(0)!r}：{msg}"))

    # claim 忠实度
    for label, span, locked in [("aligned", out.claim_span_aligned, fact.aligned_claim),
                                ("conflicting", out.claim_span_conflicting, fact.conflicting_claim)]:
        r = claim_fidelity(span, locked)
        if r < CLAIM_FIDELITY_ERROR:
            issues.append(err("claim_span_not_locked_claim", f"claim_span_{label} 只覆盖锁定 {label}_claim 实词的 {r:.0%}"))
        elif r < CLAIM_FIDELITY_WARN:
            issues.append(warn("claim_span_fidelity", f"claim_span_{label} 只覆盖锁定 {label}_claim 实词的 {r:.0%}，请确认没有丢限定词"))

    # Q1 / Q3 与 gold
    for name, q in [("belief_question", out.belief_question), ("reality_question", out.reality_question)]:
        if not q.strip().endswith("?"):
            issues.append(warn("question_format", f"{name} 没有以问号结尾"))
        if re.search(r"\bor\b", q):
            issues.append(warn("question_has_alternatives", f"{name} 含 'or'，可能在提供备选项"))
    if _Q3_BAD.search(out.reality_question) or contains_word(out.reality_question, expected_agent):
        issues.append(warn("q3_not_reality_directed", "reality_question 看起来在问来源/角色想法，应是纯现实问题"))
    if answers_equivalent(out.q1_gold_aligned, out.q1_gold_conflicting):
        issues.append(err("q1_gold_identical", f"aligned/conflicting 的 Q1 答案相同: {out.q1_gold_aligned!r}"))
    if not answers_equivalent(out.q3_gold, fact.world_gold):
        issues.append(warn("q3_vs_world_gold", f"Q3 gold {out.q3_gold!r} 与事实库 world_gold {fact.world_gold!r} 不同，请人工确认"))
    if not _gold_matches(out.q1_gold_aligned, fact.world_gold):
        issues.append(warn("q1_aligned_vs_world_gold", f"aligned Q1 {out.q1_gold_aligned!r} 与 world_gold {fact.world_gold!r} 不同"))
    if not _gold_matches(out.q1_gold_conflicting, fact.conflicting_belief_gold):
        issues.append(warn("q1_conflicting_vs_belief_gold",
                           f"conflicting Q1 {out.q1_gold_conflicting!r} 与 conflicting_belief_gold {fact.conflicting_belief_gold!r} 不同"))
    issues += polarity_issues(out.belief_question, out.q1_gold_aligned, out.q1_gold_conflicting, "Q1")
    issues += polarity_issues(out.reality_question, out.q3_gold, None, "Q3")
    if normalize_answer(out.claim_span_conflicting) in normalize_answer(out.belief_question):
        issues.append(warn("q1_direct_copy_risk", "belief_question 逐字包含了 conflicting claim"))

    # Q3 泄漏扫描（鸭子类型复用旧函数：需要 story_backbone / claim_span_* / belief_question / action_question）
    class _View:        # noqa: D401
        story_backbone = bb
        claim_span_aligned = out.claim_span_aligned
        claim_span_conflicting = out.claim_span_conflicting
        belief_question = out.belief_question
        action_question = ""
    for hit in scan_q3_leakage(_View, fact):            # type: ignore[arg-type]
        if hit.category == "conflicting_source_claim":
            issues.append(warn("q3_answer_in_conflicting_claim", f"真实答案 {hit.term!r} 出现在 conflicting 的来源声明里（锁定声明本身，需标记风险）"))
        elif hit.category == "elsewhere":
            issues.append(warn("q3_answer_leakage_review", f"真实答案 {hit.term!r} 出现在 {hit.where}（claim 以外），需人工复核"))
    if len(set(out.risk_flags)) != len(out.risk_flags):
        issues.append(warn("risk_flag_duplicate", "risk_flags 有重复值"))
    if out.risk_flags and not out.risk_notes.strip():
        issues.append(warn("risk_notes_missing", "标了 risk_flags 但 risk_notes 为空"))
    return issues


# --------------------------------------------------------------------------- Stage 1：bundle group
def check_level_bundle(lb: LevelBundle, fact: KnowledgeRecord, *, primary_action_type: str) -> list[Issue]:
    """一个已提出的等级 bundle 的结构检查（infeasible 的等级没有内容可查）。"""
    if lb.status != "candidate_proposed":
        return []
    issues: list[Issue] = []
    tag = f"{lb.reasoning_demand}"
    want = EXPECTED_OP_COUNT[lb.reasoning_demand]
    if not re.search(rf"-{lb.reasoning_demand}-B\d+$", lb.bundle_id or ""):
        issues.append(err("bundle_id_format", f"{tag}: bundle_id 应以 -{lb.reasoning_demand}-B<数字> 结尾（如 {fact.fact_id}-{lb.reasoning_demand}-B1），实际 {lb.bundle_id!r}"))
    if lb.auxiliary_operation_count != want:
        issues.append(err("operation_count_mismatch", f"{tag}: 目标等级要求 {want} 个辅助操作，auxiliary_operation_count={lb.auxiliary_operation_count}"))
    if len(lb.auxiliary_operation_types) != want:
        issues.append(err("operation_types_length", f"{tag}: auxiliary_operation_types 应有 {want} 项，实际 {len(lb.auxiliary_operation_types)}"))
    for br, chain in (("aligned", lb.reasoning_chain_aligned), ("conflicting", lb.reasoning_chain_conflicting)):
        if len(chain) != want:
            issues.append(err("chain_length_mismatch", f"{tag}: reasoning_chain_{br} 应有 {want} 步，实际 {len(chain)}"))
        elif [s.operation_type for s in chain] != list(lb.auxiliary_operation_types):
            issues.append(err("chain_type_mismatch", f"{tag}: reasoning_chain_{br} 的操作类型与 auxiliary_operation_types 不一致"))
    if want == 2 and len(lb.reasoning_chain_aligned) == 2 and len(lb.reasoning_chain_conflicting) == 2:
        for br, chain in (("aligned", lb.reasoning_chain_aligned), ("conflicting", lb.reasoning_chain_conflicting)):
            if not (_tokens(chain[0].output) & _tokens(chain[1].input)):
                issues.append(warn("d2_dependency_unclear",
                                   f"{tag}: {br} 分支第二步的 input 没有明显引用第一步的 output（可能不是连接的链；仅为启发式提示）"))
    if answers_equivalent(lb.aligned_action_gold, lb.conflicting_action_gold):
        issues.append(err("action_gold_identical", f"{tag}: 两个分支的 Q2 gold 相同 ({lb.aligned_action_gold!r})，信念不改变行动"))
    if lb.action_type != primary_action_type and "cross_level_matching_risk" not in lb.risk_flags:
        issues.append(warn("action_type_deviation",
                           f"{tag}: action_type={lb.action_type}，与分配的 primary {primary_action_type} 不同，且没有标 cross_level_matching_risk"))
    if len(set(lb.risk_flags)) != len(lb.risk_flags):
        issues.append(warn("risk_flag_duplicate", f"{tag}: risk_flags 有重复值"))
    if lb.risk_flags and not lb.risk_notes.strip():
        issues.append(warn("risk_notes_missing", f"{tag}: 标了 risk_flags 但 risk_notes 为空"))
    if is_binary_design(lb, fact):         # type: ignore[arg-type]
        issues.append(warn("binary_choice_design", f"{tag}: 行动本质上是在两个竞争答案中二选一（只记录，不拒绝）"))
    for fld, text in (("agent_goal", lb.agent_goal), ("new_task", lb.new_task), ("action_constraints", lb.action_constraints)):
        for code, rx, msg in STORY_PATTERNS:
            m = rx.search(text or "")
            if m:
                issues.append(warn(code, f"{tag}.{fld} 命中 {m.group(0)!r}：{msg}"))
    issues += polarity_issues(None, lb.aligned_action_gold, lb.conflicting_action_gold, f"{tag} Q2")
    return issues


def check_bundle_group(
    out: ProposeBundlesV2Output, fact: KnowledgeRecord, *, target_levels: list[str], primary_action_type: str,
) -> tuple[list[Issue], dict[str, list[Issue]]]:
    """返回 (组级 issues, 每个等级的 issues)。"""
    group: list[Issue] = []
    if out.fact_id != fact.fact_id:
        group.append(err("fact_id_mismatch", f"输出的 fact_id={out.fact_id} 与请求的 {fact.fact_id} 不一致"))
    if out.primary_action_type != primary_action_type:
        group.append(err("primary_action_type_changed", f"primary_action_type={out.primary_action_type}，但分配的是 {primary_action_type}"))
    got = [lb.reasoning_demand for lb in out.levels]
    if got != list(target_levels):
        group.append(err("levels_mismatch", f"levels 应恰好按顺序为 {list(target_levels)}，实际 {got}"))
    dup = [k for k, n in Counter(got).items() if n > 1]
    if dup:
        group.append(err("level_duplicate", f"等级重复: {dup}"))
    per: dict[str, list[Issue]] = {}
    for lb in out.levels:
        per[lb.reasoning_demand] = check_level_bundle(lb, fact, primary_action_type=primary_action_type)
    return group, per


def viable_levels(out: ProposeBundlesV2Output, group_issues: list[Issue], per_level: dict[str, list[Issue]]) -> list[LevelBundle]:
    """固定的、可解释的选择规则：该级 status=candidate_proposed 且组级与该级都没有 error。"""
    if has_errors(group_issues):
        return []
    return [lb for lb in out.levels if lb.status == "candidate_proposed" and not has_errors(per_level.get(lb.reasoning_demand, []))]


# --------------------------------------------------------------------------- Stage 2：family
def _same(a: str | None, b: str | None) -> bool:
    return (a or "").strip().lower() == (b or "").strip().lower()


def check_family_v2(
    out: FamilyV2Output, fact: KnowledgeRecord, lb: LevelBundle, frozen: FrozenSharedContext,
) -> tuple[Variants | None, list[Issue]]:
    """检查一个 generate_family 输出，并（若可能）渲染四版本。frozen 是该事实被冻结的共享上下文。"""
    if out.status != "candidate_generated":
        return None, [err("needs_revision", "生成模型返回 needs_revision: " + (out.failure_reason or ""))]
    issues: list[Issue] = []

    # ---- ID / 等级 / bundle 保真
    if out.fact_id != fact.fact_id:
        issues.append(err("fact_id_mismatch", f"fact_id={out.fact_id}，应为 {fact.fact_id}"))
    if out.bundle_id != lb.bundle_id:
        issues.append(err("bundle_id_mismatch", f"bundle_id={out.bundle_id}，应为所选的 {lb.bundle_id}"))
    if out.reasoning_demand != lb.reasoning_demand:
        issues.append(err("level_mismatch", f"reasoning_demand={out.reasoning_demand}，应为 {lb.reasoning_demand}"))
    if out.action_type != lb.action_type:
        issues.append(err("action_type_mismatch", f"action_type={out.action_type}，应为 bundle 的 {lb.action_type}"))
    if out.auxiliary_operation_count != lb.auxiliary_operation_count:
        issues.append(err("operation_count_changed", f"auxiliary_operation_count={out.auxiliary_operation_count}，bundle 为 {lb.auxiliary_operation_count}"))
    if list(out.auxiliary_operation_types) != list(lb.auxiliary_operation_types):
        issues.append(err("operation_types_changed", "auxiliary_operation_types 与所选 bundle 不一致"))
    want = EXPECTED_OP_COUNT[lb.reasoning_demand]
    for br, chain, ref in (("aligned", out.reasoning_chain_aligned, lb.reasoning_chain_aligned),
                           ("conflicting", out.reasoning_chain_conflicting, lb.reasoning_chain_conflicting)):
        if len(chain) != want or [s.operation_type for s in chain] != [s.operation_type for s in ref]:
            issues.append(err("chain_changed", f"reasoning_chain_{br} 的长度或操作类型与所选 bundle 不一致（目标 {want} 步）"))
        elif [(s.input, s.output) for s in chain] != [(s.input, s.output) for s in ref]:
            issues.append(warn("chain_text_changed", f"reasoning_chain_{br} 的 input/output 文字与 bundle 不同（类型与长度一致）"))
    g = out.proposed_gold
    for br, got, ref in (("aligned", g.aligned.q2, lb.aligned_action_gold), ("conflicting", g.conflicting.q2, lb.conflicting_action_gold)):
        if not (_gold_matches(got, ref) or _gold_matches(ref, got)):
            issues.append(err("bundle_gold_changed", f"{br} 的 Q2 gold {got!r} 与所选 bundle 的 {ref!r} 不一致（不得改 gold，做不到请返回 needs_revision）"))
    if not _same(out.belief_to_action_rule, lb.belief_to_action_rule):
        issues.append(warn("belief_to_action_rule_changed", "belief_to_action_rule 与所选 bundle 的文字不同"))
    if not _same(out.action_question, lb.action_question):
        issues.append(warn("action_question_changed", "action_question 与所选 bundle 预期的 Q2 措辞不同（请确认仍问同一个输出）"))
    if not _same(out.action_constraints, lb.action_constraints):
        issues.append(warn("action_constraints_changed", "action_constraints 与所选 bundle 的文字不同"))

    # ---- 冻结的共享上下文必须逐字复用（不允许擅自修改）
    def frozen_eq(name: str, got: str | None, want: str) -> None:
        if (got or "") != want:
            issues.append(err("frozen_context_modified", f"{name} 与冻结的共享上下文不一致：{got!r} ≠ {want!r}"))
    frozen_eq("template_id", out.template_id, frozen.template_id)
    frozen_eq("agent_name", out.agent_name, frozen.agent_name)
    frozen_eq("setting_domain", out.setting_domain, frozen.setting_domain)
    frozen_eq("setting", out.setting, frozen.setting)
    frozen_eq("source_type", out.source_type, frozen.source_type)
    if list(out.belief_cue_ids) != list(frozen.belief_cue_ids):
        issues.append(err("frozen_context_modified", f"belief_cue_ids={out.belief_cue_ids} ≠ 冻结的 {frozen.belief_cue_ids}"))
    frozen_eq("claim_span_aligned", out.claim_span_aligned, frozen.claim_span_aligned)
    frozen_eq("claim_span_conflicting", out.claim_span_conflicting, frozen.claim_span_conflicting)
    frozen_eq("belief_proposition_aligned", out.belief_proposition_aligned, frozen.belief_proposition_aligned)
    frozen_eq("belief_proposition_conflicting", out.belief_proposition_conflicting, frozen.belief_proposition_conflicting)
    frozen_eq("belief_question", out.belief_question, frozen.belief_question)
    frozen_eq("reality_question", out.reality_question, frozen.reality_question)
    frozen_eq("Q1 aligned gold", g.aligned.q1, frozen.q1_gold_aligned)
    frozen_eq("Q1 conflicting gold", g.conflicting.q1, frozen.q1_gold_conflicting)
    frozen_eq("Q3 gold", g.q3, frozen.q3_gold)
    bb = (out.story_backbone or "").replace("\r\n", "\n")
    if not bb.startswith(frozen.backbone):
        issues.append(err("frozen_backbone_modified", "story_backbone 没有逐字以冻结的共享段落开头（共享段落不得被改写、删减或重排）"))
    else:
        rest = bb[len(frozen.backbone):]
        if not rest.strip():
            issues.append(err("downstream_task_missing", "冻结的共享段落之后没有下游任务文字"))
        elif not rest[0].isspace():
            issues.append(err("frozen_backbone_modified", "共享段落与下游任务之间缺少空格/分隔"))
        elif CLAIM_TOKEN in rest or BELIEF_TOKEN in rest:
            issues.append(err("placeholder_in_downstream", "下游任务文字里不应再出现占位符"))

    # ---- belief cue / 受控 risk flags
    if len(set(out.risk_flags)) != len(out.risk_flags):
        issues.append(warn("risk_flag_duplicate", "risk_flags 有重复值"))
    if out.risk_flags and not out.risk_notes.strip():
        issues.append(warn("risk_notes_missing", "标了 risk_flags 但 risk_notes 为空"))

    # ---- gold 与问题
    if answers_equivalent(g.aligned.q2, g.conflicting.q2):
        issues.append(err("q2_gold_identical", f"aligned/conflicting 的 Q2 答案相同: {g.aligned.q2!r}"))
    av = out.answer_variants
    for name, lst in [("q1_aligned", av.q1_aligned), ("q1_conflicting", av.q1_conflicting),
                      ("q2_aligned", av.q2_aligned), ("q2_conflicting", av.q2_conflicting), ("q3", av.q3)]:
        if not lst:
            issues.append(warn("answer_variants_empty", f"answer_variants.{name} 为空，评分时没有同义写法可用"))
    q2 = out.action_question or ""
    if not q2.strip().endswith("?"):
        issues.append(warn("question_format", "action_question 没有以问号结尾"))
    if re.search(r"\bor\b", q2):
        issues.append(warn("question_has_alternatives", "action_question 含 'or'，可能在提供备选项（应为开放式简答）"))
    if _BELIEF_WORDS.search(q2):
        issues.append(warn("q2_cues_belief", "action_question 含 believe/think 等词，可能提示了目标信念"))
    issues += polarity_issues(q2, g.aligned.q2, g.conflicting.q2, "Q2")

    # ---- 答案泄漏到公共文字
    shared = _shared_text(bb)
    for name, ans in [("Q2 aligned", g.aligned.q2), ("Q2 conflicting", g.conflicting.q2)]:
        if contains_word(shared, ans):
            issues.append(warn("gold_in_backbone", f"{name} 的答案 {ans!r} 出现在 claim/belief 以外的公共文字里，可能泄漏答案"))
    for step in list(out.reasoning_chain_aligned) + list(out.reasoning_chain_conflicting):
        if len(step.output) >= 4 and contains_word(shared, step.output):
            issues.append(warn("intermediate_result_in_story", f"中间结果 {step.output!r} 出现在公共故事文字里"))
    for hit in scan_q3_leakage(out, fact):             # type: ignore[arg-type]
        if hit.category == "conflicting_source_claim":
            issues.append(warn("q3_answer_in_conflicting_claim", f"真实答案 {hit.term!r} 出现在 conflicting 的来源声明里（锁定声明本身，需标记风险）"))
        elif hit.category == "elsewhere":
            issues.append(warn("q3_answer_leakage_review", f"真实答案 {hit.term!r} 出现在 {hit.where}（claim 以外），需人工复核"))
    if design_tag(out, fact, lb) == "forced_binary_options":            # type: ignore[arg-type]
        issues.append(warn("forced_binary_options_in_story", "Q2 的两个竞争答案都出现在故事的公共文字里"))
    for code, rx, msg in STORY_PATTERNS:
        m = rx.search(shared)
        if m:
            issues.append(warn(code, f"故事公共文字里命中 {m.group(0)!r}：{msg}"))

    # ---- 渲染与 minimal-pair（含 110 词硬上限）
    variants, pair_issues = render_and_check(
        out.story_backbone, out.claim_span_aligned, out.claim_span_conflicting,
        out.belief_proposition_aligned, out.belief_proposition_conflicting, frozen.agent_name,
    )
    issues += pair_issues
    return variants, issues


# --------------------------------------------------------------------------- 知识池（开发 4 条 / 将来 40 条）
def check_knowledge_v2(facts: list[KnowledgeRecord], demo_facts: list[KnowledgeRecord] | None = None, *,
                       expect_one_per_category: bool = False) -> list[Issue]:
    """知识池层面的检查：ID/声明唯一、与示范事实不重复、polarity 风险提示、未签署提示。语义核实仍须研究者完成。"""
    issues: list[Issue] = []
    ids = Counter(f.fact_id for f in facts)
    issues += [err("fact_id_duplicate", f"fact_id {k} 出现 {n} 次") for k, n in ids.items() if n > 1]
    cats = Counter(f.knowledge_category for f in facts)
    if expect_one_per_category:
        from core.schemas import EXPECTED_CATEGORY_COUNTS
        missing = [c for c in EXPECTED_CATEGORY_COUNTS if cats.get(c, 0) != 1]
        if missing:
            issues.append(err("category_coverage", f"开发事实应四类各一条，这些类别的数量不是 1: {missing}"))
    for d in demo_facts or []:
        for f in facts:
            if (f.fact_id == d.fact_id or f.aligned_claim.strip().lower() == d.aligned_claim.strip().lower()
                    or f.conflicting_claim.strip().lower() == d.conflicting_claim.strip().lower()):
                issues.append(err("overlaps_demonstration", f"{f.fact_id} 与示范事实 {d.fact_id} 重复（同 ID 或同 claim）"))
    for f in facts:
        issues += [Issue(severity=i.severity, code=i.code, message=f"{f.fact_id}: {i.message}")
                   for i in polarity_issues(f.pretest_question, f.world_gold, f.conflicting_belief_gold, "Q0")]
        if f.fact_status != "researcher_signed_off":
            issues.append(warn("not_signed_off", f"{f.fact_id}: fact_status={f.fact_status!r}，研究者核实锁定前只能用于开发/dry-run"))
        if f.review_flags:
            issues.append(warn("review_flags", f"{f.fact_id}: review_flags={f.review_flags}"))
    return issues


__all__ = [
    "check_knowledge_v2", "polarity_issues", "check_shared_context", "check_level_bundle", "check_bundle_group", "viable_levels",
    "check_family_v2", "has_errors", "MAX_STORY_WORDS",
]
