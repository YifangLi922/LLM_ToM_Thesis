"""v2 数据模型（对应 generator_guideline_v2.md / generator_model_prompt_v2.md）。

与 schemas.py（v1.1，历史/legacy，保持不动）并存：这里只定义 v2 新增或改变的结构，
共用的基础类型（KnowledgeRecord、Issue、Variants、GoldPair/ProposedGold/AnswerVariants …）直接从 schemas.py 引入。

三种造题 mode 的输出（会被转成 strict JSON Schema 交给 Structured Outputs，所以沿用 v1.1 的约束：
所有对象 extra="forbid"，所有字段都是必填键、可空用 `X | None`，不使用 default / minLength 等 strict 模式可能不支持的关键字）：
  - generate_shared_context  —— 调用端新增 mode（不在 v2 model prompt 正文里）：每条事实只生成一次、之后冻结的
                                “信念形成段落”；不含任何下游任务、行动答案或中间推理结果；
  - propose_bundles          —— 同一事实联合提出 D0/D1/D2 的 bundle（不是故事），每级有自己的状态；
  - generate_family          —— 用一个已选 bundle + 冻结的共享上下文写出可渲染的 backbone 与 Q1–Q3。
语义是否成立不由 schema 保证；跨字段与语义相关的检查在 validate_v2.py。
"""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, model_validator

from core.schemas import (
    ActionType, AnswerVariants, BeliefCue, GoldPair, Issue, KnowledgeRecord, LLM_VALIDATION_STATUS, NamePoolGroup,
    NonEmptyStr, ProposedGold, SettingDomain, StrictModel, TemplateId, Variants, err, warn,
)

SCHEMA_VERSION_V2 = "v2-0.1.0"

# --------------------------------------------------------------------------- 枚举（来自 guideline v2 A4 / A7）
ReasoningDemand = Literal["D0", "D1", "D2"]
LEVELS: tuple[str, ...] = ("D0", "D1", "D2")
EXPECTED_OP_COUNT = {"D0": 0, "D1": 1, "D2": 2}

OperationType = Literal[
    "quantity_aggregation",       # R1
    "temporal_transformation",    # R2
    "causal_consequence",         # R3（定性后果推导）
    "constraint_based_selection", # R4
    "capacity_allocation",        # R5
]
OPERATION_TYPES: tuple[str, ...] = OperationType.__args__  # type: ignore[attr-defined]
R_CODE = {"R1": "quantity_aggregation", "R2": "temporal_transformation", "R3": "causal_consequence",
          "R4": "constraint_based_selection", "R5": "capacity_allocation"}

# guideline v2 A7 的 18 个受控 risk_flags（比 v1.1 多 5 个）
RiskFlagV2 = Literal[
    "agent_prior_knowledge_risk", "source_acceptance_ambiguity", "source_vs_belief_ambiguity", "action_ambiguity",
    "q2_copy_shortcut", "q2_non_tom_difficulty", "overconstrained_story", "unnatural_redundancy",
    "q3_answer_leakage", "world_fact_scope_risk", "template_task_mismatch", "near_duplicate_structure",
    "implicit_belief_leakage", "reasoning_level_mismatch", "operation_dependency_risk",
    "condition_reasoning_asymmetry", "cross_level_matching_risk", "q2_goal_independence",
]
RISK_FLAGS_V2: tuple[str, ...] = RiskFlagV2.__args__  # type: ignore[attr-defined]

TaskMode = Literal["generate_shared_context", "propose_bundles", "generate_family"]
GenerationMethod = Literal["zero_shot", "few_shot"]
LevelStatus = Literal["candidate_proposed", "infeasible"]

# 每个 fact × level 槽位的最终状态（统计时区分“未生成 / 失败 / 被筛掉”，见计划 §8）
SlotStatus = Literal[
    "not_attempted",            # 还没跑到（或上游阶段失败）
    "bundle_infeasible",        # 模型合规地报告该级无法设计
    "bundle_rejected",          # bundle 未通过结构检查，没有进入第二阶段
    "generation_failed",        # 调用失败 / 输出不可解析 / needs_revision
    "auto_rejected",            # 生成了但未通过程序检查（渲染、冻结段落、等级计数 …）
    "needs_human_review",       # 通过程序检查，等待 judge / 研究者审核
]


class ChainStep(StrictModel):
    """一个被计数的辅助推理操作：类型、输入、输出（guideline A7）。"""
    operation_type: OperationType
    input: NonEmptyStr
    output: NonEmptyStr


# --------------------------------------------------------------------------- 0. generate_shared_context
class SharedAnswerVariants(StrictModel):
    q1_aligned: list[str]
    q1_conflicting: list[str]
    q3: list[str]


class SharedContextOutput(StrictModel):
    """每条事实一份、冻结后供 D0/D1/D2 复用的“信念形成段落”。

    只建立信念形成情境：不含下游任务、行动答案、中间推理结果。backbone 恰好含一个 {{CLAIM_SPAN}} 和一个
    {{BELIEF_INSERTION}}，且后者是整段的最后内容（之后不再有文字，下游任务由后续等级接在后面）。"""
    task_mode: str = Field(description="Must be 'generate_shared_context'.")
    fact_id: NonEmptyStr
    status: Literal["candidate_generated", "needs_revision"]
    template_id: TemplateId | None
    agent_name: NonEmptyStr | None = Field(description="Exactly the assigned agent_name.")
    setting_domain: SettingDomain | None = Field(description="Exactly the assigned setting_domain.")
    setting: NonEmptyStr | None = Field(description="Assigned setting_label if given, else one specific natural setting.")
    source_type: NonEmptyStr | None
    belief_cue_ids: list[BeliefCue] = Field(description="One or two cue ids; [] when needs_revision.")
    shared_context_backbone: NonEmptyStr | None = Field(
        description="Belief-acquisition text with exactly one {{CLAIM_SPAN}} and one {{BELIEF_INSERTION}}; "
                    "{{BELIEF_INSERTION}} is the very last token. No downstream task, action, answer or result.")
    claim_span_aligned: NonEmptyStr | None
    claim_span_conflicting: NonEmptyStr | None
    belief_proposition_aligned: NonEmptyStr | None = Field(
        description="Affirmative finite-clause complement: no initial 'that', no agent name, no final punctuation.")
    belief_proposition_conflicting: NonEmptyStr | None
    belief_question: NonEmptyStr | None = Field(description="Q1: what the named agent believes (shared by all levels).")
    reality_question: NonEmptyStr | None = Field(description="Q3: the actual world fact (shared by all levels).")
    q1_gold_aligned: NonEmptyStr | None
    q1_gold_conflicting: NonEmptyStr | None
    q3_gold: NonEmptyStr | None
    answer_variants: SharedAnswerVariants | None
    risk_flags: list[RiskFlagV2]
    risk_notes: str
    validation_status: str | None = Field(description="Exactly 'needs_human_review' when candidate_generated, else null.")
    failure_reason: str | None

    @model_validator(mode="after")
    def _check(self) -> "SharedContextOutput":
        if self.task_mode != "generate_shared_context":
            raise ValueError("task_mode 必须是 'generate_shared_context'")
        if self.status == "needs_revision":
            if not (self.failure_reason and self.failure_reason.strip()):
                raise ValueError("needs_revision 必须在 failure_reason 里给出具体原因")
            return self
        required = ["template_id", "agent_name", "setting_domain", "setting", "source_type", "shared_context_backbone",
                    "claim_span_aligned", "claim_span_conflicting", "belief_proposition_aligned",
                    "belief_proposition_conflicting", "belief_question", "reality_question", "q1_gold_aligned",
                    "q1_gold_conflicting", "q3_gold", "answer_variants"]
        missing = [f for f in required if getattr(self, f) is None]
        if missing:
            raise ValueError(f"status=candidate_generated 时这些字段不能为 null: {missing}")
        if self.failure_reason is not None and self.failure_reason.strip():
            raise ValueError("status=candidate_generated 时 failure_reason 必须为 null")
        if not 1 <= len(self.belief_cue_ids) <= 2:
            raise ValueError("belief_cue_ids 应为 1–2 个 (guideline A4)")
        if self.validation_status != LLM_VALIDATION_STATUS:
            raise ValueError(f"validation_status 必须是 {LLM_VALIDATION_STATUS!r}")
        return self


class FrozenSharedContext(StrictModel):
    """由代码从通过检查的 SharedContextOutput 生成并冻结的记录（模型不能再改）。
    context_id 是全部冻结内容的哈希；所有等级、两种方法（zero/few-shot）共用同一份。"""
    context_id: str
    fact_id: str
    template_id: TemplateId
    agent_name: str
    name_pool_group: NamePoolGroup | None
    setting_domain: SettingDomain
    setting: str
    source_type: str
    belief_cue_ids: list[BeliefCue]
    backbone: str
    claim_span_aligned: str
    claim_span_conflicting: str
    belief_proposition_aligned: str
    belief_proposition_conflicting: str
    belief_question: str
    reality_question: str
    q1_gold_aligned: str
    q1_gold_conflicting: str
    q3_gold: str
    answer_variants: SharedAnswerVariants
    risk_flags: list[RiskFlagV2]
    risk_notes: str

    def model_payload(self) -> dict:
        """发给 generate_family 的 shared_belief_context（不含 context_id 以外的流水线元数据）。"""
        d = self.model_dump(exclude={"name_pool_group"})
        return d


# --------------------------------------------------------------------------- 1. propose_bundles（matched group）
class LevelBundle(StrictModel):
    """一个等级的 knowledge–action bundle（guideline A5 的兼容性闸门）。infeasible 时内容字段为 null/空列表。"""
    reasoning_demand: ReasoningDemand
    status: LevelStatus
    bundle_id: NonEmptyStr | None = Field(description="Ends with '-<level>-B1', e.g. 'K31-D1-B1'.")
    failure_reason: str | None = Field(description="Concrete reason when infeasible; null otherwise.")
    agent_goal: NonEmptyStr | None = Field(description="The agent's practical goal (no story prose).")
    new_task: NonEmptyStr | None = Field(description="The NEW downstream task, distinct from the information encounter.")
    action_constraints: NonEmptyStr | None = Field(
        description="Constraints/quantities from which the golds follow. Never a list of candidate answers or if-then rules.")
    action_type: ActionType | None
    target_output: NonEmptyStr | None = Field(description="The single action/output/parameter Q2 asks for.")
    action_question: NonEmptyStr | None = Field(description="The expected Q2 wording (open question, no cue to the belief).")
    aligned_action_gold: NonEmptyStr | None
    conflicting_action_gold: NonEmptyStr | None
    belief_to_action_rule: NonEmptyStr | None
    auxiliary_operation_count: int | None
    auxiliary_operation_types: list[OperationType] = Field(description="Ordered; [] for D0 and when infeasible.")
    reasoning_chain_aligned: list[ChainStep]
    reasoning_chain_conflicting: list[ChainStep]
    matching_notes: str | None = Field(description="Deviations from the shared task context across levels, or a short statement of none.")
    risk_flags: list[RiskFlagV2]
    risk_notes: str

    @model_validator(mode="after")
    def _check(self) -> "LevelBundle":
        if self.status == "infeasible":
            if not (self.failure_reason and self.failure_reason.strip()):
                raise ValueError("infeasible 必须给出实质性的 failure_reason")
            if self.auxiliary_operation_types or self.reasoning_chain_aligned or self.reasoning_chain_conflicting:
                raise ValueError("infeasible 的操作列表和推理链必须为空")
            return self
        required = ["bundle_id", "agent_goal", "new_task", "action_constraints", "action_type", "target_output", "action_question",
                    "aligned_action_gold",
                    "conflicting_action_gold", "belief_to_action_rule", "auxiliary_operation_count", "matching_notes"]
        missing = [f for f in required if getattr(self, f) is None]
        if missing:
            raise ValueError(f"candidate_proposed 时这些字段不能为 null: {missing}")
        if self.failure_reason is not None and self.failure_reason.strip():
            raise ValueError("candidate_proposed 时 failure_reason 必须为 null")
        return self


class ProposeBundlesV2Output(StrictModel):
    task_mode: str = Field(description="Must be 'propose_bundles'.")
    fact_id: NonEmptyStr
    status: Literal["candidates_proposed", "no_valid_bundle"]
    primary_action_type: ActionType
    shared_goal_context: NonEmptyStr | None = Field(description="The common goal/task context shared across the levels.")
    levels: list[LevelBundle] = Field(description="Exactly one record per requested target level, in order.")
    failure_reason: str | None

    @model_validator(mode="after")
    def _check(self) -> "ProposeBundlesV2Output":
        if self.task_mode != "propose_bundles":
            raise ValueError("task_mode 必须是 'propose_bundles'")
        ok = [lb for lb in self.levels if lb.status == "candidate_proposed"]
        if self.status == "candidates_proposed":
            if not ok:
                raise ValueError("status=candidates_proposed 时至少要有一个 candidate_proposed 的等级")
            if self.shared_goal_context is None:
                raise ValueError("candidates_proposed 时必须给出 shared_goal_context")
        else:
            if ok:
                raise ValueError("status=no_valid_bundle 只能在所有请求等级都 infeasible 时使用")
            if not (self.failure_reason and self.failure_reason.strip()):
                raise ValueError("no_valid_bundle 必须给出实质性的 failure_reason")
        return self


# --------------------------------------------------------------------------- 2. generate_family
class FamilyV2Output(StrictModel):
    """status=candidate_generated 时所有内容字段必填；needs_revision 时内容字段可为 null，但必须给出具体 failure_reason。"""
    task_mode: str = Field(description="Must be 'generate_family'.")
    fact_id: NonEmptyStr
    bundle_id: NonEmptyStr
    reasoning_demand: ReasoningDemand
    status: Literal["candidate_generated", "needs_revision"]
    template_id: TemplateId | None
    agent_name: NonEmptyStr | None
    setting_domain: SettingDomain | None
    setting: NonEmptyStr | None
    source_type: NonEmptyStr | None
    belief_cue_ids: list[BeliefCue]
    action_type: ActionType | None
    story_backbone: NonEmptyStr | None = Field(
        description="The frozen shared backbone verbatim (through {{BELIEF_INSERTION}}), then one space and the "
                    "downstream task text. No other placeholders.")
    claim_span_aligned: NonEmptyStr | None
    claim_span_conflicting: NonEmptyStr | None
    belief_proposition_aligned: NonEmptyStr | None
    belief_proposition_conflicting: NonEmptyStr | None
    belief_question: NonEmptyStr | None
    action_question: NonEmptyStr | None
    reality_question: NonEmptyStr | None
    proposed_gold: ProposedGold | None
    answer_variants: AnswerVariants | None
    action_constraints: NonEmptyStr | None
    belief_to_action_rule: NonEmptyStr | None
    auxiliary_operation_count: int | None
    auxiliary_operation_types: list[OperationType]
    reasoning_chain_aligned: list[ChainStep]
    reasoning_chain_conflicting: list[ChainStep]
    matching_notes: str | None
    risk_flags: list[RiskFlagV2]
    risk_notes: str
    validation_status: str | None
    failure_reason: str | None

    @model_validator(mode="after")
    def _check(self) -> "FamilyV2Output":
        if self.task_mode != "generate_family":
            raise ValueError("task_mode 必须是 'generate_family'")
        if self.status == "needs_revision":
            if not (self.failure_reason and self.failure_reason.strip()):
                raise ValueError("needs_revision 必须在 failure_reason 里给出具体原因")
            return self
        required = [
            "template_id", "agent_name", "setting_domain", "setting", "source_type", "action_type", "story_backbone",
            "claim_span_aligned", "claim_span_conflicting", "belief_proposition_aligned", "belief_proposition_conflicting",
            "belief_question", "action_question", "reality_question", "proposed_gold", "answer_variants",
            "action_constraints", "belief_to_action_rule", "auxiliary_operation_count", "matching_notes",
        ]
        missing = [f for f in required if getattr(self, f) is None]
        if missing:
            raise ValueError(f"status=candidate_generated 时这些字段不能为 null: {missing}")
        if self.failure_reason is not None and self.failure_reason.strip():
            raise ValueError("status=candidate_generated 时 failure_reason 必须为 null")
        if len(self.belief_cue_ids) > 2:
            raise ValueError("belief_cue_ids 最多两个 (guideline A4)")
        if self.validation_status != LLM_VALIDATION_STATUS:
            raise ValueError(f"validation_status 必须是 {LLM_VALIDATION_STATUS!r}")
        return self


# --------------------------------------------------------------------------- 流水线主记录
class CandidateV2(StrictModel):
    """一次候选生成的唯一记录（多次尝试各有自己的 candidate_id，不覆盖）。human_validated 恒为 False。"""
    candidate_id: str
    experiment_id: str
    method: GenerationMethod
    group_id: str
    fact_id: str
    family_id: str                 # 例如 K31_D1：一个等级下的一套四条件故事
    reasoning_demand: ReasoningDemand
    attempt: int
    shared_context_id: str
    bundle: LevelBundle
    template_id: TemplateId
    agent_name: str
    setting_domain: SettingDomain
    setting: str
    action_type: ActionType
    story_backbone: str
    claim_span_aligned: str
    claim_span_conflicting: str
    belief_proposition_aligned: str
    belief_proposition_conflicting: str
    questions: dict[str, str]      # q1 / q2 / q3
    proposed_gold: ProposedGold
    answer_variants: AnswerVariants
    auxiliary_operation_count: int
    auxiliary_operation_types: list[str]
    reasoning_chain_aligned: list[ChainStep]
    reasoning_chain_conflicting: list[ChainStep]
    belief_to_action_rule: str
    matching_notes: str
    risk_flags: list[RiskFlagV2]
    risk_notes: str
    variants: Variants | None
    word_counts: dict[str, int]
    q3_leakage_scan: list[dict]
    validation_status: Literal["needs_human_review", "auto_rejected"]
    human_validated: Literal[False]
    issues: list[Issue]
    demo_ids: list[str]
    provenance: dict


__all__ = [n for n in dir() if not n.startswith("_")]
