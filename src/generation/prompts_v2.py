"""v2 造题请求的构造。

结构（每次请求完全无状态）：
  instructions = generator_model_prompt_v2.md（正文原样，**代码不修改**）+ 调用端补充说明（COMMON + 该 mode 的补充）。
                 补充说明只解释 JSON 字段约定、冻结段落的用法、占位符位置，不改变任何科学规则。
                 两种方法（zero-shot / few-shot）使用**完全相同**的 instructions；
  input        = [示范对 …]（仅 few-shot）+ 最后一条带标签的 TARGET TASK 消息（见 llm_client.build_input_messages）。

三种 mode：
  generate_shared_context —— 调用端新增 mode（不在 v2 prompt 正文里）：每条事实只调用一次，**不带示范**，两种方法共用其冻结结果；
  propose_bundles / generate_family —— v2 prompt 正文定义的两个 mode。

发给模型的 payload 只含锁定事实（不含 fact_status 等流水线元数据）、分配的槽位、所选 bundle、冻结的共享上下文。
示范投影（demos.py）用同一批 payload 构造函数，保证示范与真实请求的输入形状一致。
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

from core.common import MODEL_PROMPT_V2_PATH, sha256_text
from core.schemas import KnowledgeRecord
from generation.schemas_v2 import FrozenSharedContext, LevelBundle

_PART_B_MARKERS = ("# Part B", "## B1.", "## B5.", "DEMO0")


COMMON_ADDENDUM = (
    "Caller-side output contract (it does not change the research specification above). "
    "Return only the JSON object required by the schema for the given task_mode. Every key in the schema must be present "
    "(use null or an empty list where the schema allows it). risk_flags may contain only values from the controlled "
    "vocabulary; risk_notes is a single string (\"\" when there are no flags). Never output the words 'validated', "
    "'approved' or 'human_gold_confirmed'. "
    "The request is a conversation. Any earlier messages labelled 'EXAMPLE n INPUT' / the assistant message after them are "
    "reviewed demonstrations of structure only: never copy their facts, claims, names, settings, numbers, answers or wording. "
    "The real task is always the last message, labelled 'TARGET TASK INPUT'; only its fact_record, assignments and other "
    "inputs apply to your output. If `revision_feedback` is present and non-empty, your previous attempt failed automatic checks: "
    "fix every listed problem."
)

SHARED_CONTEXT_ADDENDUM = (
    "task_mode=generate_shared_context: write ONLY the shared belief-acquisition context for this one locked fact. It is "
    "generated once, then frozen and reused verbatim by the D0, D1 and D2 stories of this fact, so it must establish only how the "
    "assigned agent comes to encounter the locked claim through the assigned template, and nothing that belongs to a "
    "particular level. Do NOT include any downstream task, plan, goal-directed action, quantity, date, constraint, intended "
    "action, answer to any later question, or intermediate result, and do not say what the agent will do next. "
    "shared_context_backbone must contain exactly one {{CLAIM_SPAN}} and exactly one {{BELIEF_INSERTION}}; "
    "{{BELIEF_INSERTION}} must be the very last thing in the backbone, directly after the sentence that contains "
    "{{CLAIM_SPAN}} (after that sentence's final punctuation), with no text after it; the downstream task will be appended after it. "
    "Keep it short (about 35-60 words) so that every level still fits the 110-word limit for the whole implicit story. "
    "Use assignments.template_id, agent_name (with agent_pronouns for any pronoun) and setting_domain exactly; if "
    "assignments.setting_label is non-null use it as `setting`, otherwise choose one specific, natural setting within the "
    "domain that is broad enough for several kinds of later tasks. Use one or two belief-support cues (belief_cue_ids) that "
    "suit the template, and keep them from asserting the target belief. "
    "Both claim spans must fit the same grammatical slot and each must restate the locked aligned_claim / conflicting_claim "
    "itself (same content and qualifiers); belief propositions are affirmative finite-clause complements without an initial "
    "'that', without the agent's name and without final punctuation (the caller builds the fixed explicit sentence). "
    "Also give the shared Q1 (belief_question: what the named agent believes) and Q3 (reality_question: the actual fact) with "
    "short open golds: q3_gold and the aligned Q1 gold must express fact_record.world_gold, and the conflicting Q1 gold "
    "fact_record.conflicting_belief_gold. Do not write Q2. "
    "When status is candidate_generated, failure_reason must be null and validation_status must be exactly \"needs_human_review\". "
    "When status is needs_revision, give a concrete failure_reason and set every nullable content field and validation_status "
    "to null and belief_cue_ids to []."
)

PROPOSE_ADDENDUM = (
    "task_mode=propose_bundles: propose a MATCHED group of bundles (not stories) for this fact. `levels` must contain exactly "
    "one record for each entry of target_levels, in the same order. For each level set status to candidate_proposed or "
    "infeasible; for an infeasible level give a concrete failure_reason, set every nullable content field to null and leave "
    "the lists empty. Use status candidates_proposed when at least one level is candidate_proposed; use no_valid_bundle only when "
    "every requested level is infeasible (then levels are all infeasible and failure_reason is substantive). "
    "For every proposed level: bundle_id must be '<fact_id>-<level>-B1' (e.g. K31-D1-B1); reasoning_demand must equal the "
    "level; auxiliary_operation_count must be 0 for D0, 1 for D1 and 2 for D2; auxiliary_operation_types lists the counted "
    "operations in order using only the five core types; reasoning_chain_aligned and reasoning_chain_conflicting each contain "
    "one record per counted operation with the same operation types in the same order as auxiliary_operation_types (both "
    "branches use the same operations and rules; only the inputs/outputs change with the belief); D0 has empty lists. For D2 "
    "the output of the first operation must be an input to the second. "
    "Use assignments.primary_action_type as action_type for every level; if a level genuinely needs another type, use it, "
    "explain it in matching_notes and flag cross_level_matching_risk. The belief-acquisition context (assignments.template_id, "
    "agent_name, setting_domain and setting_label) is already fixed by the caller and is the same for all levels: design each "
    "level's goal and task so they are natural in that setting for that agent, with no hidden rule or missing fact, and do not "
    "redesign the source. agent_goal is the agent's goal and new_task the NEW downstream task, action_constraints its constraints/quantities and "
    "action_question the expected Q2 wording asking for exactly target_output without cueing the belief (no story prose in any of them); shared_goal_context is the goal common to the levels. "
    "Following A8, design every bundle around an OPEN answer space: the agent produces a value (writes, sets, schedules, "
    "labels, books, buys or builds something); never design a task whose answer is only determinate if the candidate answers "
    "are listed, and do not rely on if-then decision rules. Avoid yes/no or can/cannot answers. "
    "aligned_action_gold and conflicting_action_gold are short Q2 answers that must differ."
)

FAMILY_ADDENDUM = (
    "task_mode=generate_family: realize the selected_bundle exactly as given (same bundle_id, reasoning_demand, action_type, "
    "action_constraints, belief_to_action_rule, the two Q2 golds, auxiliary_operation_count/types and the two reasoning chains). "
    "shared_belief_context is FROZEN: story_backbone must begin with shared_belief_context.backbone verbatim, character for "
    "character, including its {{CLAIM_SPAN}} and {{BELIEF_INSERTION}}; then a single space; then the downstream task text that "
    "realizes the bundle (no other placeholders). Copy template_id, agent_name, setting_domain, setting, source_type, "
    "belief_cue_ids, claim_span_aligned/conflicting, belief_proposition_aligned/conflicting, belief_question, reality_question "
    "and the Q1/Q3 golds exactly from shared_belief_context, and write only the downstream task yourself. "
    "The downstream text must supply every quantity and constraint the bundle needs, must not state the golds or any intermediate "
    "result, and must not list candidate answers (A8). Use assignments.agent_pronouns for pronouns. action_question (Q2) should be the selected "
    "bundle's action_question (keep its wording unless it needs a minimal fix to read naturally after the downstream text). The whole implicit story (backbone with the claim span "
    "filled in) must not exceed 110 words; longer stories are rejected automatically. "
    "When status is candidate_generated, failure_reason must be null and validation_status must be exactly "
    "\"needs_human_review\". If the bundle cannot be realized faithfully, return status needs_revision with a concrete "
    "failure_reason, set every nullable content field and validation_status to null and the lists to []; do not alter the "
    "bundle or the frozen context. If `revision_feedback` is non-empty, your previous attempt failed automatic checks: fix every "
    "listed problem."
)

_MODE_ADDENDA = {
    "generate_shared_context": SHARED_CONTEXT_ADDENDUM,
    "propose_bundles": PROPOSE_ADDENDUM,
    "generate_family": FAMILY_ADDENDUM,
}
MODES = tuple(_MODE_ADDENDA)


def load_prompt_v2(path: Path = MODEL_PROMPT_V2_PATH) -> str:
    """读取 v2 model prompt 正文（原样）。若发现研究者专用内容（Part B / 示范草稿标记）则拒绝发送。"""
    text = Path(path).read_text(encoding="utf-8")
    leaked = [m for m in _PART_B_MARKERS if m in text]
    if leaked:
        raise ValueError(f"{Path(path).name} 含有不应发送给造题模型的研究者专用内容: {leaked}")
    return text


def build_instructions(mode: str, prompt_text: str | None = None) -> str:
    if mode not in _MODE_ADDENDA:
        raise ValueError(f"未知 mode: {mode}")
    base = (prompt_text if prompt_text is not None else load_prompt_v2()).rstrip("\n")
    return base + "\n\n---\n\n" + COMMON_ADDENDUM + "\n\n" + _MODE_ADDENDA[mode]


def instructions_hash(mode: str, prompt_text: str | None = None) -> str:
    return sha256_text(build_instructions(mode, prompt_text).replace("\r\n", "\n"))


def prompt_file_hash() -> str:
    return sha256_text(load_prompt_v2().replace("\r\n", "\n"))


# --------------------------------------------------------------------------- payload 构造
def fact_payload(fact: KnowledgeRecord) -> dict[str, Any]:
    """锁定事实原样发送；fact_status 是流水线元数据，不属于锁定输入。"""
    return fact.model_dump(exclude={"fact_status"})


def shared_context_payload(
    fact: KnowledgeRecord, *, template_id: str, agent_name: str, agent_pronouns: str, setting_domain: str,
    setting_label: str | None = None,
) -> dict[str, Any]:
    return {
        "task_mode": "generate_shared_context",
        "fact_record": fact_payload(fact),
        "assignments": {"template_id": template_id, "agent_name": agent_name, "agent_pronouns": agent_pronouns,
                        "setting_domain": setting_domain, "setting_label": setting_label},
    }


def propose_payload(
    fact: KnowledgeRecord, *, target_levels: list[str], primary_action_type: str, template_id: str, agent_name: str,
    agent_pronouns: str, setting_domain: str, setting_label: str | None,
) -> dict[str, Any]:
    return {
        "task_mode": "propose_bundles",
        "fact_record": fact_payload(fact),
        "target_levels": list(target_levels),
        "assignments": {"primary_action_type": primary_action_type, "template_id": template_id, "agent_name": agent_name,
                        "agent_pronouns": agent_pronouns, "setting_domain": setting_domain, "setting_label": setting_label},
    }


def family_payload(
    fact: KnowledgeRecord, lb: LevelBundle, frozen: FrozenSharedContext, *, agent_pronouns: str,
    revision_feedback: list[str] | None = None,
) -> dict[str, Any]:
    return {
        "task_mode": "generate_family",
        "fact_record": fact_payload(fact),
        "selected_bundle": lb.model_dump(mode="json"),
        "shared_belief_context": frozen.model_payload(),
        "assignments": {"template_id": frozen.template_id, "agent_name": frozen.agent_name, "agent_pronouns": agent_pronouns,
                        "setting_domain": frozen.setting_domain, "setting_label": frozen.setting,
                        "action_type": lb.action_type, "reasoning_demand": lb.reasoning_demand},
        "revision_feedback": list(revision_feedback or []),
    }
