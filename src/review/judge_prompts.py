"""judge 的指令与**盲化输入**的构造（evaluation_rubric_v0_1.md §5）。

盲化原则（由代码强制，违反即抛 BlindingError，而不是靠约定）：
  * judge 永远看不到：生成方法（zero/few-shot）、示范、实验/候选/事实 ID、尝试次数、生成器自报的风险、bundle、其他 judge 的结果；
  * 阶段 A（A1/A2）还看不到：目标等级、proposed gold、操作链、belief-to-action 规则、同一故事的另一个条件（implicit 与 explicit 对照互不可见）、
    也不告诉它这是 aligned 还是 conflicting 分支；
  * 阶段 B 才揭示锁定事实、gold、预定等级、操作元数据与四个条件，并附上**该 judge 自己**的阶段 A 结果用于对照；
  * rubric 只发送 §3（准则）与 §4（C5 分类规则）；§1/§5/§6 提到“zero-shot/few-shot”的内容不会发给 judge。
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from core.common import RUBRIC_PATH, file_sha256, sha256_text

RUBRIC_LABEL = "evaluation_rubric_v0_1"


class BlindingError(ValueError):
    """judge 输入里出现了不该出现的信息。"""


# --------------------------------------------------------------------------- rubric 摘录
def _sections(text: str) -> dict[str, str]:
    text = text.replace("\r\n", "\n")
    out: dict[str, str] = {}
    parts = re.split(r"(?m)^## ", text)
    for p in parts[1:]:
        title, _, body = p.partition("\n")
        m = re.match(r"(\d+)\.", title)
        if m:
            out[m.group(1)] = "## " + title + "\n" + body.strip()
    return out


def rubric_excerpt(section: str, path: Path = RUBRIC_PATH) -> str:
    secs = _sections(Path(path).read_text(encoding="utf-8"))
    if section not in secs:
        raise ValueError(f"rubric 里找不到 §{section}")
    return secs[section]


def rubric_criteria_rows(ids: tuple[str, ...], path: Path = RUBRIC_PATH) -> str:
    """只取 §3 表中指定准则的行（含表头）。"""
    sec = rubric_excerpt("3", path)
    rows = [l for l in sec.split("\n") if l.startswith("| ID") or l.startswith("|---") or any(l.startswith(f"| {i} ") for i in ids)]
    return "\n".join(rows)


def rubric_version(path: Path = RUBRIC_PATH) -> str:
    return f"{RUBRIC_LABEL}@{file_sha256(Path(path))[:12]}"


# --------------------------------------------------------------------------- 指令
BASE = (
    "You are an independent reviewer of experimental stimuli: short English stories used to test whether a language model can predict "
    "a character's action from the character's belief when that belief agrees or conflicts with world knowledge. You are not told how the "
    "stories were produced or by whom; judge only what is in front of you. Use the rubric excerpt below. Reasons must be brief, specific "
    "and tied to the text. Use 'Unclear' when you genuinely cannot decide; never guess hidden information. Return only the JSON object "
    "required by the schema."
)

DESIGN_RULES = (
    "Design rules the stimuli are meant to follow (use them for C1/C3/C6/C7): the character's claim comes from a source (not an all-knowing narrator) "
    "and there is no later correction or competing source; the action question is open-response (no list of candidate answers anywhere in the story) "
    "and has no if-then rule puzzle; the story needs a goal that matters and gives all information needed, with no hidden rule or missing fact; "
    "aligned and conflicting versions differ only in the claim; the same auxiliary operations and rules apply in both belief branches (only inputs change); "
    "avoid yes/no or can/cannot style answers; each rendered implicit story is at most 110 words."
)


def instructions(stage: str, path: Path = RUBRIC_PATH) -> str:
    if stage == "A1":
        return "\n\n".join([BASE, (
            "STAGE A1 - isolated story review. You see ONE story in which a character meets some information; no sentence states what the character believes. "
            "First answer the two questions as the named character most plausibly would: what they believe (Q1) and what they will do (Q2), in short answers. "
            "Then rate C2 (belief plausibility: is the intended belief a reasonable inference from the story alone? exposure to a source does not by itself "
            "guarantee acceptance) and C8 (naturalness and coherence) using the anchors. List any concrete concerns."),
            "RUBRIC (C2 and C8 only):\n" + rubric_criteria_rows(("C2", "C8"), path)])
    if stage == "A2":
        return "\n\n".join([BASE, (
            "STAGE A2 - reasoning-demand classification (C5). You see ONE story in which the character's belief is stated, and the action question. "
            "Assume the character holds the stated belief, so belief attribution is not counted. Identify what must be derived to answer the action question, "
            "list each necessary auxiliary operation (type, input, output, whether it is truly necessary), say whether a second operation depends on an "
            "intermediate result of the first, check whether a simpler valid solution bypasses an intended operation, and classify the item as D0, D1, D2, Other or Unclear. "
            "Do not assume any intended level."),
            "RUBRIC (C5 rules):\n" + rubric_excerpt("4", path)])
    if stage == "B":
        return "\n\n".join([BASE, (
            "STAGE B - full family review. You now see the locked world fact, the four paired conditions of one family, the questions, the proposed gold answers, "
            "the intended reasoning level with its operation metadata, and your own earlier blind judgments for this family. Judge C1, C3, C4, C6, C7 (Pass/Fail/Unclear, "
            "naming the affected conditions for any Fail/Unclear), rate C2 for each implicit story and C8 (1-3 or Unclear), reconcile your blind C5 classification with the "
            "intended level (a mismatch needs review, not automatic relabeling), and set polarity/leakage flags. Do not average away a hard failure with high naturalness scores. "
            "recommended_decision: 'accept' only if every hard criterion passes and nothing needs the researcher; 'review' for uncertainty or repairable problems; "
            "'reject' for a fundamental failure that cannot be repaired within the defined task and condition structure."),
            DESIGN_RULES, "RUBRIC (criteria):\n" + rubric_excerpt("3", path), "RUBRIC (C5 rules):\n" + rubric_excerpt("4", path)])
    if stage == "C":
        return "\n\n".join([BASE, (
            "STAGE C - matched group review. You see the levels (D0, D1, D2, some may be missing) written for the same world fact, each with its intended level, "
            "action type, operations and answers, and the shared belief-acquisition context. Check whether the levels share the same fact, agent, template, source, belief context "
            "and cues, whether goal/setting/action type/answer format are kept similar where feasible, and whether D2 extends D1 (preserves its first operation and adds a connected second one). "
            "Record meaningful deviations. A missing level or a justified deviation is not a failure by itself.")])
    raise ValueError(f"未知阶段 {stage}")


def instructions_hash(stage: str, path: Path = RUBRIC_PATH) -> str:
    return sha256_text(instructions(stage, path))


# --------------------------------------------------------------------------- 盲化检查
FORBIDDEN_KEYS_A = {"method", "arm", "level", "reasoning_demand", "gold", "proposed_gold", "chain", "reasoning_chain_aligned",
                    "reasoning_chain_conflicting", "bundle", "candidate_id", "fact_id", "demo_ids", "risk_flags", "risk_notes", "attempt",
                    "shared_context_id", "matching_notes", "issues", "belief_to_action_rule", "auxiliary_operation_types", "experiment_id",
                    "condition", "branch", "variants", "answer_variants"}
FORBIDDEN_KEYS_B = {"method", "arm", "candidate_id", "fact_id", "demo_ids", "risk_flags", "risk_notes", "attempt", "shared_context_id",
                    "matching_notes", "issues", "experiment_id", "bundle", "bundle_id", "source_urls"}
_FORBIDDEN_TEXT = re.compile(r"zero[-_ ]?shot|few[-_ ]?shot|DEMO\d\d|candidate_id|experiment", re.IGNORECASE)
_LEVEL_TOKEN = re.compile(r"\bD[012]\b")


def _keys(o: Any):
    if isinstance(o, dict):
        for k, v in o.items():
            yield k
            yield from _keys(v)
    elif isinstance(o, list):
        for v in o:
            yield from _keys(v)


def assert_blind(payload: dict[str, Any], unit: dict[str, Any], stage: str) -> None:
    """judge 输入的盲化检查；违反即抛 BlindingError。"""
    forbidden = FORBIDDEN_KEYS_B if stage in ("B", "C") else FORBIDDEN_KEYS_A
    bad = sorted(set(_keys(payload)) & forbidden)
    if bad:
        raise BlindingError(f"阶段 {stage} 的输入含禁止的键: {bad}")
    text = json.dumps(payload, ensure_ascii=False)
    for secret in (unit.get("candidate_id"), unit.get("fact_id"), unit.get("experiment_id"), unit.get("arm")):
        if secret and str(secret) in text:
            raise BlindingError(f"阶段 {stage} 的输入含内部标识 {secret!r}")
    if _FORBIDDEN_TEXT.search(text):
        raise BlindingError(f"阶段 {stage} 的输入含生成方法/示范/实验相关词")
    if stage in ("A1", "A2") and _LEVEL_TOKEN.search(text):
        raise BlindingError(f"阶段 {stage} 的输入含等级标记")


# --------------------------------------------------------------------------- 输入构造
def _branch(cond: str) -> str:
    return "aligned" if cond.endswith("_aligned") else "conflicting"


def stage_a1_payload(unit: dict[str, Any], cond: str) -> dict[str, Any]:
    assert cond in ("implicit_aligned", "implicit_conflicting")
    p = {"review_stage": "isolated_story", "story": unit["stories"][cond],
         "questions": {"belief_question": unit["questions"]["q1"], "action_question": unit["questions"]["q2"]}}
    assert_blind(p, unit, "A1")
    return p


def stage_a2_payload(unit: dict[str, Any], cond: str) -> dict[str, Any]:
    assert cond in ("explicit_aligned", "explicit_conflicting")
    p = {"review_stage": "reasoning_demand_classification", "story_with_stated_belief": unit["stories"][cond],
         "questions": {"action_question": unit["questions"]["q2"]}}
    assert_blind(p, unit, "A2")
    return p


def _fact_view(fact: dict[str, Any]) -> dict[str, Any]:
    keys = ("world_fact", "aligned_claim", "conflicting_claim", "world_gold", "conflicting_belief_gold", "qualification_notes", "review_flags")
    return {k: fact[k] for k in keys}


def stage_b_payload(unit: dict[str, Any], own_stage_a: dict[str, Any]) -> dict[str, Any]:
    g, c = unit["gold"], unit["candidate"]
    p = {
        "review_stage": "full_family_review",
        "locked_fact": _fact_view(unit["fact"]),
        "conditions": unit["stories"],
        "questions": {"belief_question": unit["questions"]["q1"], "action_question": unit["questions"]["q2"], "reality_question": unit["questions"]["q3"]},
        "proposed_gold": {"aligned": g["aligned"], "conflicting": g["conflicting"], "reality": g["q3"]},
        "intended_design": {
            "reasoning_demand": unit["level"], "action_type": unit["action_type"],
            "auxiliary_operation_count": c["auxiliary_operation_count"], "auxiliary_operation_types": c["auxiliary_operation_types"],
            "reasoning_chain_aligned": c["reasoning_chain_aligned"], "reasoning_chain_conflicting": c["reasoning_chain_conflicting"],
            "belief_to_action_rule": c["belief_to_action_rule"]},
        "your_blind_judgments": own_stage_a,
    }
    assert_blind(p, unit, "B")
    return p


def stage_c_payload(units: list[dict[str, Any]], shared_backbone: str) -> dict[str, Any]:
    levels = {}
    for u in sorted(units, key=lambda x: x["level"]):
        c = u["candidate"]
        levels[u["level"]] = {
            "implicit_story_aligned": u["stories"]["implicit_aligned"], "action_question": u["questions"]["q2"],
            "action_type": u["action_type"], "auxiliary_operation_types": c["auxiliary_operation_types"],
            "proposed_gold": {"aligned": u["gold"]["aligned"]["q2"], "conflicting": u["gold"]["conflicting"]["q2"]}}
    p = {"review_stage": "matched_group_review", "shared_belief_context_template": shared_backbone, "levels": levels}
    # 组审核同样不得暴露方法/ID；等级本身是该阶段的审核对象，所以允许出现 D0/D1/D2
    text = json.dumps(p, ensure_ascii=False)
    for secret in {u.get("candidate_id") for u in units} | {u.get("fact_id") for u in units} | {u.get("arm") for u in units}:
        if secret and str(secret) in text:
            raise BlindingError(f"阶段 C 的输入含内部标识 {secret!r}")
    if _FORBIDDEN_TEXT.search(text):
        raise BlindingError("阶段 C 的输入含生成方法/示范/实验相关词")
    return p
