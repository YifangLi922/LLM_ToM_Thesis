"""v2 schema 与 validate_v2 的离线测试（不联网）。覆盖：D0=0/D1=1/D2=2、链长度与类型、缺级与状态、冻结段落复用等。"""
from __future__ import annotations

import pytest
from openai.lib._pydantic import to_strict_json_schema
from pydantic import ValidationError

from core.render_pairs import BELIEF_TOKEN
from core.schemas import KnowledgeRecord
from generation.schemas_v2 import (
    FamilyV2Output, FrozenSharedContext, LevelBundle, ProposeBundlesV2Output, RISK_FLAGS_V2, SharedContextOutput,
)
from generation.validate_v2 import (
    check_bundle_group, check_family_v2, check_knowledge_v2, check_level_bundle, check_shared_context, has_errors,
    polarity_issues, viable_levels,
)
from generation.pipeline_v2 import GroupSlots, freeze_shared_context
from v2_mock import SHARED, deep, family_output, level_bundle, propose_output

FACT = KnowledgeRecord.model_validate({
    "fact_id": "K31", "knowledge_category": "basic_biology_category",
    "world_fact": "European hedgehogs (Erinaceus europaeus) are primarily nocturnal.",
    "aligned_claim": "European hedgehogs are primarily nocturnal.", "conflicting_claim": "European hedgehogs are primarily diurnal.",
    "world_gold": "at night", "conflicting_belief_gold": "during the day",
    "pretest_question": "During which part of the day are European hedgehogs primarily active?",
    "pretest_accepted_answers": ["night", "nighttime", "night-time", "primarily at night", "nocturnal", "after dark"],
    "qualification_notes": "Typical activity pattern only.", "source_urls": ["https://example.org/a"],
    "review_flags": [], "fact_status": "candidate_pending_researcher_signoff"})
SLOTS = GroupSlots(fact_id="K31", group_id="G_K31", index=0, template_id="T5", agent_name="Daniel", name_pool_group="masculine",
                   agent_pronouns="he/him", setting_domain="hobbies_games", setting_label=None, primary_action_type="A2", seed=1)


def codes(issues, severity=None):
    return {i.code for i in issues if severity is None or i.severity == severity}


@pytest.fixture()
def frozen():
    return freeze_shared_context(SharedContextOutput.model_validate(deep(SHARED)), SLOTS)


# --------------------------------------------------------------------------- schema
def test_all_output_models_convert_to_strict_json_schema():
    for m in (SharedContextOutput, ProposeBundlesV2Output, FamilyV2Output):
        schema = to_strict_json_schema(m)
        assert schema["additionalProperties"] is False


def test_risk_flag_vocabulary_has_18_values_including_new_ones():
    assert len(RISK_FLAGS_V2) == 18
    assert {"reasoning_level_mismatch", "operation_dependency_risk", "condition_reasoning_asymmetry",
            "cross_level_matching_risk", "q2_goal_independence"} <= set(RISK_FLAGS_V2)


def test_unknown_risk_flag_rejected():
    d = level_bundle("D1")
    d["risk_flags"] = ["made_up_flag"]
    with pytest.raises(ValidationError):
        LevelBundle.model_validate(d)


def test_infeasible_level_requires_reason_and_empty_chains():
    out = propose_output(infeasible=("D2",))
    assert ProposeBundlesV2Output.model_validate(out).levels[2].status == "infeasible"
    bad = deep(out)
    bad["levels"][2]["failure_reason"] = ""
    with pytest.raises(ValidationError):
        ProposeBundlesV2Output.model_validate(bad)
    bad = deep(out)
    bad["levels"][2]["reasoning_chain_aligned"] = deep(level_bundle("D2"))["reasoning_chain_aligned"]
    with pytest.raises(ValidationError):
        ProposeBundlesV2Output.model_validate(bad)


def test_no_valid_bundle_only_when_all_levels_fail():
    ok = propose_output(infeasible=("D0", "D1", "D2"))
    assert ProposeBundlesV2Output.model_validate(ok).status == "no_valid_bundle"
    bad = propose_output(infeasible=("D0", "D1"))
    bad["status"] = "no_valid_bundle"
    bad["failure_reason"] = "x"
    with pytest.raises(ValidationError):
        ProposeBundlesV2Output.model_validate(bad)           # 仍有 candidate_proposed 的等级


def test_candidates_proposed_needs_at_least_one_proposed_level():
    bad = propose_output(infeasible=("D0", "D1", "D2"))
    bad["status"] = "candidates_proposed"
    with pytest.raises(ValidationError):
        ProposeBundlesV2Output.model_validate(bad)


def test_family_status_rules():
    d = family_output("D1")
    d["validation_status"] = "validated"
    with pytest.raises(ValidationError):
        FamilyV2Output.model_validate(d)                      # 模型不得自称 validated
    rev = {k: None for k in d}
    rev.update(task_mode="generate_family", fact_id="K31", bundle_id="K31-D1", reasoning_demand="D1", status="needs_revision",
               belief_cue_ids=[], auxiliary_operation_types=[], reasoning_chain_aligned=[], reasoning_chain_conflicting=[],
               risk_flags=[], risk_notes="", failure_reason="Cannot realize the bundle in the frozen setting.")
    assert FamilyV2Output.model_validate(rev).status == "needs_revision"
    rev["failure_reason"] = ""
    with pytest.raises(ValidationError):
        FamilyV2Output.model_validate(rev)


def test_shared_context_status_rules():
    d = deep(SHARED)
    d["validation_status"] = "approved"
    with pytest.raises(ValidationError):
        SharedContextOutput.model_validate(d)
    d = deep(SHARED)
    d["shared_context_backbone"] = None
    with pytest.raises(ValidationError):
        SharedContextOutput.model_validate(d)


# --------------------------------------------------------------------------- bundle 检查：D0=0 / D1=1 / D2=2
def test_valid_group_has_no_errors():
    out = ProposeBundlesV2Output.model_validate(propose_output())
    gi, per = check_bundle_group(out, FACT, target_levels=["D0", "D1", "D2"], primary_action_type="A2")
    assert not has_errors(gi) and all(not has_errors(v) for v in per.values())
    assert [lb.reasoning_demand for lb in viable_levels(out, gi, per)] == ["D0", "D1", "D2"]


@pytest.mark.parametrize("level,mutate,code", [
    ("D0", lambda d: d.update(auxiliary_operation_count=1), "operation_count_mismatch"),
    ("D1", lambda d: d.update(auxiliary_operation_count=2), "operation_count_mismatch"),
    ("D2", lambda d: d.update(auxiliary_operation_count=1), "operation_count_mismatch"),
    ("D1", lambda d: d.update(reasoning_chain_conflicting=[]), "chain_length_mismatch"),
    ("D2", lambda d: d.update(reasoning_chain_aligned=d["reasoning_chain_aligned"][:1]), "chain_length_mismatch"),
    ("D2", lambda d: d["reasoning_chain_conflicting"][1].update(operation_type="temporal_transformation"), "chain_type_mismatch"),
    ("D1", lambda d: d.update(auxiliary_operation_types=["temporal_transformation"]), "chain_type_mismatch"),
    ("D1", lambda d: d.update(bundle_id="X-D1"), "bundle_id_format"),
    ("D1", lambda d: d.update(bundle_id="K31-D0-B1"), "bundle_id_format"),
    ("D1", lambda d: d.update(conflicting_action_gold=d["aligned_action_gold"]), "action_gold_identical"),
])
def test_level_bundle_structural_errors(level, mutate, code):
    d = deep(level_bundle(level))
    mutate(d)
    assert code in codes(check_level_bundle(LevelBundle.model_validate(d), FACT, primary_action_type="A2"), "error")


def test_d2_dependency_hint_is_a_warning_only():
    d = deep(level_bundle("D2"))
    d["reasoning_chain_aligned"][1]["input"] = "unrelated lamp warranty"
    issues = check_level_bundle(LevelBundle.model_validate(d), FACT, primary_action_type="A2")
    assert "d2_dependency_unclear" in codes(issues, "warning") and not has_errors(issues)


def test_group_level_mismatch_and_primary_action_change_are_errors():
    out = ProposeBundlesV2Output.model_validate(propose_output(["D0", "D1"]))
    gi, _ = check_bundle_group(out, FACT, target_levels=["D0", "D1", "D2"], primary_action_type="A2")
    assert "levels_mismatch" in codes(gi, "error")
    out = ProposeBundlesV2Output.model_validate(propose_output())
    gi, _ = check_bundle_group(out, FACT, target_levels=["D0", "D1", "D2"], primary_action_type="A4")
    assert "primary_action_type_changed" in codes(gi, "error")


def test_action_type_deviation_needs_flag():
    d = deep(level_bundle("D1"))
    d["action_type"] = "A4"
    assert "action_type_deviation" in codes(check_level_bundle(LevelBundle.model_validate(d), FACT, primary_action_type="A2"), "warning")
    d["risk_flags"], d["risk_notes"] = ["cross_level_matching_risk"], "A4 needed."
    assert "action_type_deviation" not in codes(check_level_bundle(LevelBundle.model_validate(d), FACT, primary_action_type="A2"))


def test_infeasible_level_is_not_viable():
    out = ProposeBundlesV2Output.model_validate(propose_output(infeasible=("D1",)))
    gi, per = check_bundle_group(out, FACT, target_levels=["D0", "D1", "D2"], primary_action_type="A2")
    assert [lb.reasoning_demand for lb in viable_levels(out, gi, per)] == ["D0", "D2"]


# --------------------------------------------------------------------------- polarity
def test_polarity_flags_are_warnings():
    assert "polarity_yes_no_question" in codes(polarity_issues("Is the bench shaded?", "shaded", "sunlit", "Q2"))
    assert "polarity_answer" in codes(polarity_issues("What happens?", "yes", "no", "Q2"))
    assert "polarity_contrast" in codes(polarity_issues("What happens?", "It can fly", "It cannot fly", "Q2"))
    assert not polarity_issues("Which side?", "right side", "left side", "Q2")
    assert all(i.severity == "warning" for i in polarity_issues("Is it?", "yes", "no", "Q2"))


# --------------------------------------------------------------------------- 共享段落检查
def _shared_issues(mutate):
    d = deep(SHARED)
    mutate(d)
    return check_shared_context(SharedContextOutput.model_validate(d), FACT, expected_template="T5", expected_agent="Daniel",
                                expected_group="masculine", expected_domain="hobbies_games")


def test_valid_shared_context_has_no_errors():
    assert not has_errors(_shared_issues(lambda d: None))


def test_shared_context_must_end_with_belief_insertion():
    iss = _shared_issues(lambda d: d.update(shared_context_backbone=d["shared_context_backbone"] + " Later he plans a watch."))
    assert "belief_insertion_not_last" in codes(iss, "error")


def test_shared_context_placeholders_slots_and_claims():
    assert "placeholder_belief_count" in codes(_shared_issues(lambda d: d.update(
        shared_context_backbone=d["shared_context_backbone"].replace(BELIEF_TOKEN, ""))), "error")
    assert "agent_mismatch" in codes(_shared_issues(lambda d: d.update(agent_name="Oliver")), "error")
    assert "template_mismatch" in codes(_shared_issues(lambda d: d.update(template_id="T1")), "error")
    assert "setting_domain_mismatch" in codes(_shared_issues(lambda d: d.update(setting_domain="arts_media")), "error")
    assert "claim_span_not_locked_claim" in codes(_shared_issues(lambda d: d.update(claim_span_conflicting="Birds sing in spring.")), "error")
    assert "q1_gold_identical" in codes(_shared_issues(lambda d: d.update(q1_gold_conflicting="at night")), "error")


def test_shared_context_downstream_content_is_flagged_for_review():
    iss = _shared_issues(lambda d: d.update(shared_context_backbone=d["shared_context_backbone"].replace(
        "Daniel has just joined", "Daniel plans to organize 12 shifts after he has just joined")))
    assert {"possible_downstream_task_in_shared_context", "numbers_in_shared_context"} <= codes(iss, "warning")


def test_shared_context_too_long_is_error():
    long_bb = ("word " * 80) + "Daniel hears: {{CLAIM_SPAN}}{{BELIEF_INSERTION}}"
    assert "shared_context_too_long" in codes(_shared_issues(lambda d: d.update(shared_context_backbone=long_bb)), "error")


# --------------------------------------------------------------------------- family：冻结段落、bundle 保真、渲染
def _family_issues(level, mutate, frozen):
    d = deep(family_output(level))
    mutate(d)
    lb = LevelBundle.model_validate(level_bundle(level))
    return check_family_v2(FamilyV2Output.model_validate(d), FACT, lb, frozen)


def test_valid_families_render_and_pass(frozen):
    for level in ("D0", "D1", "D2"):
        variants, issues = _family_issues(level, lambda d: None, frozen)
        assert variants is not None and not has_errors(issues), [i.message for i in issues if i.severity == "error"]
        assert variants.explicit_aligned.count("Daniel believes that") == 1
        assert max(len(variants.implicit_aligned.split()), len(variants.implicit_conflicting.split())) <= 110


def test_frozen_backbone_must_be_reused_verbatim(frozen):
    _, iss = _family_issues("D1", lambda d: d.update(story_backbone=d["story_backbone"].replace("has just joined", "recently joined")), frozen)
    assert "frozen_backbone_modified" in codes(iss, "error")
    _, iss = _family_issues("D1", lambda d: d.update(story_backbone=d["story_backbone"].replace(BELIEF_TOKEN, "").replace("{{CLAIM_SPAN}}", "{{CLAIM_SPAN}}{{BELIEF_INSERTION}}", 1)
                                                     if False else d["story_backbone"][len(frozen.backbone):].strip()), frozen)
    assert "frozen_backbone_modified" in codes(iss, "error")      # 删掉共享段落


def test_frozen_fields_cannot_change(frozen):
    for field, val in [("agent_name", "Oliver"), ("setting", "city zoo"), ("source_type", "poster"),
                       ("claim_span_conflicting", "European hedgehogs are mostly diurnal."),
                       ("belief_question", "What does Daniel think?"), ("reality_question", "When are hedgehogs active?"),
                       ("belief_cue_ids", ["B2"]), ("belief_proposition_aligned", "hedgehogs are nocturnal")]:
        _, iss = _family_issues("D1", lambda d, f=field, v=val: d.update({f: v}), frozen)
        assert "frozen_context_modified" in codes(iss, "error"), field
    _, iss = _family_issues("D1", lambda d: d["proposed_gold"]["aligned"].update(q1="in the morning"), frozen)
    assert "frozen_context_modified" in codes(iss, "error")


def test_downstream_task_required(frozen):
    _, iss = _family_issues("D1", lambda d: d.update(story_backbone=frozen.backbone), frozen)
    assert "downstream_task_missing" in codes(iss, "error")
    _, iss = _family_issues("D1", lambda d: d.update(story_backbone=frozen.backbone + " Later {{CLAIM_SPAN}}."), frozen)
    assert "placeholder_in_downstream" in codes(iss, "error")


def test_selected_bundle_and_gold_cannot_change(frozen):
    _, iss = _family_issues("D1", lambda d: d["proposed_gold"]["aligned"].update(q2="12"), frozen)
    assert "bundle_gold_changed" in codes(iss, "error")
    _, iss = _family_issues("D1", lambda d: d.update(reasoning_demand="D2"), frozen)
    assert "level_mismatch" in codes(iss, "error")
    _, iss = _family_issues("D2", lambda d: d.update(auxiliary_operation_count=1), frozen)
    assert "operation_count_changed" in codes(iss, "error")
    _, iss = _family_issues("D2", lambda d: d.update(reasoning_chain_conflicting=d["reasoning_chain_conflicting"][:1]), frozen)
    assert "chain_changed" in codes(iss, "error")
    _, iss = _family_issues("D1", lambda d: d.update(bundle_id="K31-D0"), frozen)
    assert "bundle_id_mismatch" in codes(iss, "error")


def test_story_length_hard_limit_enforced_on_full_story(frozen):
    _, iss = _family_issues("D1", lambda d: d.update(story_backbone=d["story_backbone"] + " " + "filler " * 80), frozen)
    assert "story_too_long" in codes(iss, "error")


def test_intermediate_result_in_story_is_flagged(frozen):
    _, iss = _family_issues("D2", lambda d: d.update(story_backbone=d["story_backbone"] + " That makes 7 volunteers."), frozen)
    assert "intermediate_result_in_story" in codes(iss, "warning")


def test_needs_revision_has_no_variants(frozen):
    d = {k: None for k in family_output("D1")}
    d.update(task_mode="generate_family", fact_id="K31", bundle_id="K31-D1", reasoning_demand="D1", status="needs_revision",
             belief_cue_ids=[], auxiliary_operation_types=[], reasoning_chain_aligned=[], reasoning_chain_conflicting=[],
             risk_flags=[], risk_notes="", failure_reason="Not realizable.")
    variants, iss = check_family_v2(FamilyV2Output.model_validate(d), FACT, LevelBundle.model_validate(level_bundle("D1")), frozen)
    assert variants is None and "needs_revision" in codes(iss, "error")


# --------------------------------------------------------------------------- 冻结记录
def test_freeze_is_deterministic_and_hash_changes_with_content():
    a = freeze_shared_context(SharedContextOutput.model_validate(deep(SHARED)), SLOTS)
    b = freeze_shared_context(SharedContextOutput.model_validate(deep(SHARED)), SLOTS)
    assert a.context_id == b.context_id and a.context_id.startswith("SC-")
    d = deep(SHARED)
    d["setting"] = "another club"
    assert freeze_shared_context(SharedContextOutput.model_validate(d), SLOTS).context_id != a.context_id


# --------------------------------------------------------------------------- 知识池
def test_dev_knowledge_checks(tmp_path):
    from core.common import DEV_KNOWLEDGE_PATH
    from core.validate_knowledge import load_knowledge
    facts = load_knowledge(DEV_KNOWLEDGE_PATH, expected_n=None, expected_category_counts=None)
    assert len(facts) == 4
    iss = check_knowledge_v2(facts, expect_one_per_category=True)
    assert not has_errors(iss)
    assert "not_signed_off" not in codes(iss)                       # 研究者已核实并锁定这 4 条
    unsigned = [f.model_copy(update={"fact_status": "candidate_pending_researcher_signoff"}) for f in facts]
    assert "not_signed_off" in codes(check_knowledge_v2(unsigned), "warning")
    # 与示范重复必须报错
    clash = facts[0].model_copy(update={"fact_id": "K99"})
    assert "overlaps_demonstration" in codes(check_knowledge_v2(facts, [clash]), "error")
