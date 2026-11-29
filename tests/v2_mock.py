"""v2 离线测试用的 mock：为 K31（刺猬夜行）构造合法的三阶段输出，并提供按 mode 路由的假客户端（不联网）。"""
from __future__ import annotations

import copy
import json
from types import SimpleNamespace
from typing import Any, Callable

from fakes import FakeResp

BACKBONE = ("Daniel has just joined a local wildlife-watching club and has never seen a hedgehog. At the monthly meeting, a member "
            "who gives talks on garden mammals tells him: {{CLAIM_SPAN}}{{BELIEF_INSERTION}}")
CA, CC = "European hedgehogs are primarily nocturnal.", "European hedgehogs are primarily diurnal."
PA, PC = "European hedgehogs are primarily nocturnal", "European hedgehogs are primarily diurnal"

SHARED: dict[str, Any] = {
    "task_mode": "generate_shared_context", "fact_id": "K31", "status": "candidate_generated", "template_id": "T5",
    "agent_name": "Daniel", "setting_domain": "hobbies_games", "setting": "local wildlife-watching club",
    "source_type": "club member relaying a talk", "belief_cue_ids": ["B1", "B4"], "shared_context_backbone": BACKBONE,
    "claim_span_aligned": CA, "claim_span_conflicting": CC, "belief_proposition_aligned": PA, "belief_proposition_conflicting": PC,
    "belief_question": "When does Daniel believe European hedgehogs are primarily active?",
    "reality_question": "During which part of the day are European hedgehogs primarily active?",
    "q1_gold_aligned": "at night", "q1_gold_conflicting": "during the day", "q3_gold": "at night",
    "answer_variants": {"q1_aligned": ["at night", "night"], "q1_conflicting": ["during the day", "daytime"], "q3": ["at night", "night"]},
    "risk_flags": ["source_acceptance_ambiguity"], "risk_notes": "Implicit conflicting: a hobbyist might doubt the member's claim.",
    "validation_status": "needs_human_review", "failure_reason": None,
}

_DOWN = {
    "D0": ("Later, Daniel organizes the club's hedgehog watch. Volunteers are free at any time of day, and he wants the watchers on duty "
           "when the hedgehogs are active.", "At what time of day will Daniel put the watchers on duty?"),
    "D1": ("Later, Daniel organizes the club's hedgehog watch. Volunteers signed up as follows: four and three for the two evening shifts, "
           "five and four for the two morning shifts, and each volunteer works one shift. He wants watchers on the shifts when hedgehogs are "
           "active and lists the total number of volunteers needed.", "How many volunteers will Daniel list for the watch?"),
    "D2": ("Later, Daniel organizes the club's hedgehog watch. Volunteers signed up as follows: four and three for the two evening shifts, "
           "five and four for the two morning shifts, and each volunteer works one shift. He wants watchers on the shifts when hedgehogs are "
           "active. Each club minibus seats four volunteers, and he books the fewest minibuses that carry every volunteer needed.",
           "How many minibuses will Daniel book?"),
}
_GOLD = {"D0": ("In the evening", "In the morning"), "D1": ("7", "9"), "D2": ("2", "3")}
_CHAIN_A = [{"operation_type": "quantity_aggregation", "input": "4 and 3 volunteers on the evening shifts", "output": "7 volunteers"},
            {"operation_type": "capacity_allocation", "input": "7 volunteers; 4 seats per minibus", "output": "2 minibuses"}]
_CHAIN_C = [{"operation_type": "quantity_aggregation", "input": "5 and 4 volunteers on the morning shifts", "output": "9 volunteers"},
            {"operation_type": "capacity_allocation", "input": "9 volunteers; 4 seats per minibus", "output": "3 minibuses"}]


def level_bundle(level: str) -> dict[str, Any]:
    n = {"D0": 0, "D1": 1, "D2": 2}[level]
    ga, gc = _GOLD[level]
    return {
        "reasoning_demand": level, "status": "candidate_proposed", "bundle_id": f"K31-{level}-B1", "failure_reason": None,
        "agent_goal": f"Run the hedgehog watch ({level}).", "new_task": f"Organize the watch ({level}).",
        "action_constraints": f"Constraints for {level}.", "action_type": "A2",
        "target_output": "Plan for the watch.", "action_question": _DOWN[level][1], "aligned_action_gold": ga, "conflicting_action_gold": gc,
        "belief_to_action_rule": "Use the believed active period to pick the relevant shifts.", "auxiliary_operation_count": n,
        "auxiliary_operation_types": [s["operation_type"] for s in _CHAIN_A[:n]], "reasoning_chain_aligned": _CHAIN_A[:n],
        "reasoning_chain_conflicting": _CHAIN_C[:n], "matching_notes": "No deviation.", "risk_flags": [], "risk_notes": "",
    }


def propose_output(levels: list[str] | None = None, *, infeasible: tuple[str, ...] = ()) -> dict[str, Any]:
    levels = levels or ["D0", "D1", "D2"]
    lv = []
    for level in levels:
        if level in infeasible:
            lv.append({"reasoning_demand": level, "status": "infeasible", "bundle_id": None, "failure_reason": "No natural task.",
                       "agent_goal": None, "new_task": None, "action_constraints": None, "action_type": None, "target_output": None, "action_question": None,
                       "aligned_action_gold": None, "conflicting_action_gold": None, "belief_to_action_rule": None,
                       "auxiliary_operation_count": None, "auxiliary_operation_types": [], "reasoning_chain_aligned": [],
                       "reasoning_chain_conflicting": [], "matching_notes": None, "risk_flags": [], "risk_notes": ""})
        else:
            lv.append(level_bundle(level))
    ok = [x for x in lv if x["status"] == "candidate_proposed"]
    return {"task_mode": "propose_bundles", "fact_id": "K31", "status": "candidates_proposed" if ok else "no_valid_bundle",
            "primary_action_type": "A2", "shared_goal_context": "Organize a hedgehog watch for the club." if ok else None,
            "levels": lv, "failure_reason": None if ok else "No level is viable."}


def family_output(level: str, shared: dict[str, Any] | None = None) -> dict[str, Any]:
    s = shared or SHARED
    lb = level_bundle(level)
    down, q2 = _DOWN[level]
    ga, gc = _GOLD[level]
    return {
        "task_mode": "generate_family", "fact_id": "K31", "bundle_id": lb["bundle_id"], "reasoning_demand": level,
        "status": "candidate_generated", "template_id": s["template_id"], "agent_name": s["agent_name"],
        "setting_domain": s["setting_domain"], "setting": s["setting"], "source_type": s["source_type"],
        "belief_cue_ids": s["belief_cue_ids"], "action_type": "A2", "story_backbone": s["shared_context_backbone"] + " " + down,
        "claim_span_aligned": s["claim_span_aligned"], "claim_span_conflicting": s["claim_span_conflicting"],
        "belief_proposition_aligned": s["belief_proposition_aligned"], "belief_proposition_conflicting": s["belief_proposition_conflicting"],
        "belief_question": s["belief_question"], "action_question": q2, "reality_question": s["reality_question"],
        "proposed_gold": {"aligned": {"q1": s["q1_gold_aligned"], "q2": ga}, "conflicting": {"q1": s["q1_gold_conflicting"], "q2": gc},
                          "q3": s["q3_gold"]},
        "answer_variants": {"q1_aligned": s["answer_variants"]["q1_aligned"], "q1_conflicting": s["answer_variants"]["q1_conflicting"],
                            "q2_aligned": [ga], "q2_conflicting": [gc], "q3": s["answer_variants"]["q3"]},
        "action_constraints": lb["action_constraints"], "belief_to_action_rule": lb["belief_to_action_rule"],
        "auxiliary_operation_count": lb["auxiliary_operation_count"], "auxiliary_operation_types": lb["auxiliary_operation_types"],
        "reasoning_chain_aligned": lb["reasoning_chain_aligned"], "reasoning_chain_conflicting": lb["reasoning_chain_conflicting"],
        "matching_notes": "No deviation.", "risk_flags": [], "risk_notes": "", "validation_status": "needs_human_review",
        "failure_reason": None,
    }


class RoutedClient:
    """按请求的 task_mode（以及 level）返回预设输出的假 OpenAI 客户端；记录每次调用的参数。

    overrides: {(mode, level_or_None, call_index_for_that_key): dict | Exception | callable}；call_index 从 1 开始。"""

    def __init__(self, overrides: dict[tuple, Any] | None = None):
        self.overrides = overrides or {}
        self.calls: list[dict[str, Any]] = []
        self._count: dict[tuple, int] = {}
        self.responses = SimpleNamespace(create=self._create)

    @staticmethod
    def parse_target(kw: dict[str, Any]) -> dict[str, Any]:
        inp = kw["input"]
        last = inp[-1]["content"] if isinstance(inp, list) else inp
        return json.loads(last.split("\n", 1)[1])

    def _create(self, **kw: Any) -> FakeResp:
        target = self.parse_target(kw)
        mode = target["task_mode"]
        level = target.get("selected_bundle", {}).get("reasoning_demand")
        key = (mode, level)
        self._count[key] = self._count.get(key, 0) + 1
        self.calls.append({"mode": mode, "level": level, "kw": kw, "target": target})
        ov = self.overrides.get((mode, level, self._count[key]))
        if isinstance(ov, Exception):
            raise ov
        if callable(ov):
            ov = ov(target)
        if ov is not None:
            return FakeResp(json.dumps(ov))
        if mode == "generate_shared_context":
            return FakeResp(json.dumps(SHARED))
        if mode == "propose_bundles":
            return FakeResp(json.dumps(propose_output(target["target_levels"])))
        return FakeResp(json.dumps(family_output(level)))

    def n(self, mode: str) -> int:
        return sum(1 for c in self.calls if c["mode"] == mode)


def deep(o: Any) -> Any:
    return copy.deepcopy(o)
