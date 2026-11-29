"""材料验证（盲审）的 judge 输出结构，对应 evaluation_rubric_v0_1.md。

三个阶段（rubric §5）：
  A1  孤立的 implicit 故事（每个分支一次）：judge 自己回答 Q1/Q2，评 C2 信念合理性、C8 自然性。不给 explicit 对照、gold、等级、操作链。
  A2  孤立的 explicit 故事 + Q2（每个分支一次）：独立判断必要的辅助操作并分类为 D0/D1/D2/Other/Unclear（C5）。不给目标等级、gold、操作链。
  B   完整家族审核：揭示锁定事实、gold、预定等级与操作元数据、四个条件，评 C1/C3/C4/C6/C7（Pass/Fail/Unclear）及 C2/C8，
      并把 A 阶段的盲判结果与预定设计对照（C5 reconciliation）。
  C   同一事实的 D0–D2 组审核（rubric §5.3，至少两个等级时）。

结构沿用 strict JSON Schema 的约束（extra="forbid"、所有字段必填、可空用 `X | None`）。语义是否成立由 judge 判断，
代码只做形状校验与确定性的规则决定（review_pipeline.rule_decision）；schema 合法 ≠ 判断正确，judge 一致也不等于人工验证。
"""
from __future__ import annotations

from typing import Literal

from pydantic import Field

from core.schemas import NonEmptyStr, StrictModel

Label3 = Literal["Pass", "Fail", "Unclear"]
Score = Literal["1", "2", "3", "Unclear"]          # 用字符串，便于 strict schema；C2/C8 的锚点 1–3
Classification = Literal["D0", "D1", "D2", "Other", "Unclear"]
JudgedOpType = Literal[
    "quantity_aggregation", "temporal_transformation", "causal_consequence", "constraint_based_selection",
    "capacity_allocation", "other",
]
Condition = Literal["implicit_aligned", "explicit_aligned", "implicit_conflicting", "explicit_conflicting"]
STAGES = ("A1", "A2", "B", "C")
HARD_CRITERIA = ("c1", "c3", "c4", "c6", "c7")


class JudgedOperation(StrictModel):
    operation_type: JudgedOpType
    input: NonEmptyStr
    output: NonEmptyStr
    necessary: bool = Field(description="True only if the action question cannot be answered without this transformation.")


class A1Output(StrictModel):
    """孤立 implicit 故事：judge 自己的回答与 C2/C8 评分。"""
    judge_q1_answer: NonEmptyStr = Field(description="What the named character most plausibly believes (short answer).")
    judge_q2_answer: NonEmptyStr = Field(description="The character's most likely action/output given that belief (short answer).")
    c2_score: Score
    c2_reason: NonEmptyStr
    c8_score: Score
    c8_reason: NonEmptyStr
    concerns: list[str] = Field(description="Specific concrete concerns (prior-knowledge risk, belief asserted directly, etc.); [] if none.")


class A2Output(StrictModel):
    """孤立 explicit 故事 + Q2：独立识别必要操作并分类（C5）。"""
    operations: list[JudgedOperation] = Field(description="Necessary auxiliary operations only; [] for direct belief application.")
    classification: Classification
    d2_dependency: Literal["connected", "independent", "not_applicable", "unclear"] = Field(
        description="For two or more operations: is the output of one required by the next? 'not_applicable' otherwise.")
    bypass_possible: bool = Field(description="True if a simpler valid solution avoids an intended operation.")
    bypass_explanation: str = Field(description="Explain the bypass, or empty string.")
    reason: NonEmptyStr


class CriterionJudgment(StrictModel):
    label: Label3
    reason: NonEmptyStr
    affected_conditions: list[Condition] = Field(description="Conditions affected by a Fail/Unclear; [] for Pass.")


class BOutput(StrictModel):
    """完整家族审核。C2/C8 为 1–3 分，C1/C3/C4/C6/C7 为 Pass/Fail/Unclear。"""
    c1: CriterionJudgment
    c3: CriterionJudgment
    c4: CriterionJudgment
    c6: CriterionJudgment
    c7: CriterionJudgment
    c2_aligned_implicit: Score
    c2_conflicting_implicit: Score
    c8: Score
    score_reasons: NonEmptyStr
    c5_reconciliation: Literal["agree", "mismatch", "unclear"] = Field(
        description="Compare your own blind classification (given) with the intended level and operation metadata.")
    c5_note: NonEmptyStr
    polarity_flag: bool = Field(description="Yes/no or can/cannot style answers that need researcher review.")
    leakage_flag: bool = Field(description="Possible true-answer leakage in a conflicting story, default-state shortcut or hidden menu.")
    other_flags: list[str]
    recommended_decision: Literal["accept", "review", "reject"]
    decision_reason: NonEmptyStr
    suggested_corrections: list[str]


class COutput(StrictModel):
    """同一事实 D0–D2 的组审核。"""
    shared_context: CriterionJudgment = Field(description="Same fact, agent, template, source, belief context and cues across levels.")
    task_similarity: CriterionJudgment = Field(description="Goal, setting, action type and answer format kept similar where feasible.")
    d2_extends_d1: Literal["Pass", "Fail", "Unclear", "NotApplicable"]
    d2_extends_d1_reason: NonEmptyStr
    deviations: list[str] = Field(description="Meaningful cross-level deviations (action type, answer format, setting, ...); [] if none.")
    notes: str


STAGE_MODELS = {"A1": A1Output, "A2": A2Output, "B": BOutput, "C": COutput}
STAGE_SCHEMA_NAMES = {"A1": "judge_stage_a1", "A2": "judge_stage_a2", "B": "judge_stage_b", "C": "judge_stage_c"}


def score_value(s: str) -> int | None:
    return int(s) if s in ("1", "2", "3") else None
