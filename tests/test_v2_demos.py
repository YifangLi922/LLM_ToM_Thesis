"""few-shot 示范（canonical 池 → 两种 projection）的离线测试：无信息丢失、只含 approved 等级、两种 projection 不混入错误内容、
zero-shot 无示范、导出文件与 canonical 同步、目标事实不与示范重复。"""
from __future__ import annotations

import json

import pytest

from core.common import (
    DEMO_CANONICAL_PATH, DEMO_DIR, DEMO_FAMILY_PATH, DEMO_MANIFEST_PATH, DEMO_PROPOSE_PATH, file_sha256, read_jsonl,
)
from fewshot.demos import (
    DemoError, DemoNotApproved, DemoPool, approved_levels, build_projections, check_canonical, check_no_overlap,
    frozen_from_canonical, load_canonical, select_demos,
)
from core.llm_client import build_input_messages
from generation.pipeline_v2 import FEEDBACK_EN_V2
from generation.prompts_v2 import family_payload, propose_payload
from core.render_pairs import check_minimal_pairs, render_variants
from core.schemas import KnowledgeRecord
from generation.schemas_v2 import FamilyV2Output, FrozenSharedContext, LevelBundle, ProposeBundlesV2Output
from v2_mock import deep
from generation.validate_v2 import check_family_v2, has_errors

SELECTION = {"propose_bundles": ["DEMO01", "DEMO02", "DEMO05"],
             "generate_family": {"D0": ["DEMO01", "DEMO02", "DEMO03"], "D1": ["DEMO01", "DEMO02", "DEMO04"], "D2": ["DEMO01", "DEMO02", "DEMO04"]}}
SENT_BUT_NOT_DEMO_KEYS = ("review", "provenance", "word_counts", "researcher", "independent_validation", "selection_basis", "exclusion_reason")


@pytest.fixture(scope="module")
def canon():
    return {r["demo_id"]: r for r in load_canonical(DEMO_CANONICAL_PATH)}


@pytest.fixture(scope="module")
def pool():
    return DemoPool.load(DEMO_DIR)


def target_fact(**kw):
    base = {"fact_id": "K31", "knowledge_category": "basic_biology_category", "world_fact": "w", "aligned_claim": "Hedgehogs are nocturnal.",
            "conflicting_claim": "Hedgehogs are diurnal.", "world_gold": "at night", "conflicting_belief_gold": "by day",
            "pretest_question": "When?", "pretest_accepted_answers": ["night"], "qualification_notes": "q", "source_urls": ["https://x.org"],
            "review_flags": [], "fact_status": "candidate_pending_researcher_signoff"}
    return KnowledgeRecord.model_validate(base | kw)


# --------------------------------------------------------------------------- canonical 校验
def test_canonical_pool_has_no_validation_errors(canon):
    for r in canon.values():
        assert [i for i in check_canonical(r) if i["severity"] == "error"] == [], r["demo_id"]


def test_approved_levels_match_researchers_file(canon):
    assert {d: approved_levels(r) for d, r in canon.items()} == {
        "DEMO01": ["D0", "D1", "D2"], "DEMO02": ["D0", "D1", "D2"], "DEMO03": ["D0"], "DEMO04": ["D1", "D2"], "DEMO05": ["D0", "D1", "D2"]}


@pytest.mark.parametrize("mutate,code", [
    (lambda r: r["families_by_level"]["D1"].update(story_backbone="Another story. {{CLAIM_SPAN}}{{BELIEF_INSERTION}} Then more."), "backbone_not_prefixed"),
    (lambda r: r["families_by_level"]["D1"]["proposed_gold"]["aligned"].update(q2="12 photographs"), "q2_gold_differs"),
    (lambda r: r["families_by_level"]["D1"].update(action_question="How many?"), "action_question_differs"),
    (lambda r: r["families_by_level"]["D1"].update(claim_span_conflicting="Mushrooms are mostly plants."), "claim_span_not_locked"),
    (lambda r: r["families_by_level"]["D2"].update(belief_question="What does Hannah think?"), "shared_field_differs"),
    (lambda r: r["families_by_level"]["D2"].update(selected_bundle_id="DEMO01-D1-B1"), "bundle_id_mismatch"),
    (lambda r: r["families_by_level"]["D2"]["reasoning_chain_aligned"].pop(), "bundle_family_differs"),
    (lambda r: r["bundle_group"]["bundles_by_level"]["D1"].update(auxiliary_operation_count=2), "bundle_family_differs"),
    (lambda r: r["review"]["approved_levels"].remove("D2"), "levels_inconsistent"),
    (lambda r: r.update(shared_belief_context=r["shared_belief_context"] + " Extra task."), "shared_context_form"),
])
def test_inconsistent_canonical_records_are_rejected(canon, mutate, code):
    r = deep(canon["DEMO01"])
    mutate(r)
    assert code in {i["code"] for i in check_canonical(r) if i["severity"] == "error"} or \
        any(i["code"].endswith(code) for i in check_canonical(r) if i["severity"] == "error")


# --------------------------------------------------------------------------- 导出文件与 canonical 同步
def test_exported_files_are_up_to_date_with_canonical(canon):
    propose, family = build_projections(list(canon.values()))
    assert read_jsonl(DEMO_PROPOSE_PATH) == json.loads(json.dumps(propose))
    assert read_jsonl(DEMO_FAMILY_PATH) == json.loads(json.dumps(family))
    m = json.loads(DEMO_MANIFEST_PATH.read_text(encoding="utf-8"))
    assert m["source_sha256"] == file_sha256(DEMO_CANONICAL_PATH)
    assert m["projection_sha256"][DEMO_PROPOSE_PATH.name] == file_sha256(DEMO_PROPOSE_PATH)
    assert m["projection_sha256"][DEMO_FAMILY_PATH.name] == file_sha256(DEMO_FAMILY_PATH)


def test_building_does_not_modify_canonical_pool(canon):
    before = DEMO_CANONICAL_PATH.read_bytes()
    build_projections(list(canon.values()))
    assert DEMO_CANONICAL_PATH.read_bytes() == before


def test_exported_files_are_clean_utf8_without_replacement_characters():
    for p in (DEMO_PROPOSE_PATH, DEMO_FAMILY_PATH, DEMO_CANONICAL_PATH):
        assert "�" not in p.read_text(encoding="utf-8")


# --------------------------------------------------------------------------- 只含 approved 等级
def test_only_approved_levels_are_exported(pool):
    assert {d: pool.usable_levels(d) for d in pool.demo_ids} == {
        "DEMO01": ["D0", "D1", "D2"], "DEMO02": ["D0", "D1", "D2"], "DEMO03": ["D0"], "DEMO04": ["D1", "D2"], "DEMO05": ["D0", "D1", "D2"]}
    for d, lv in (("DEMO03", "D1"), ("DEMO03", "D2"), ("DEMO04", "D0")):
        with pytest.raises(DemoNotApproved):
            pool.family_pair(d, lv)
    assert pool.propose["DEMO03"]["target_levels"] == ["D0"] and pool.propose["DEMO04"]["target_levels"] == ["D1", "D2"]
    assert [x["reasoning_demand"] for x in pool.propose_pair("DEMO03")[1]["levels"]] == ["D0"]        # 被排除的等级不会出现在输出里
    assert [x["reasoning_demand"] for x in pool.propose_pair("DEMO04")[1]["levels"]] == ["D1", "D2"]
    assert "DEMO04-D0" not in DEMO_FAMILY_PATH.read_text(encoding="utf-8")


# --------------------------------------------------------------------------- 无信息丢失
def test_projection_preserves_every_researcher_field(canon, pool):
    for demo_id, r in canon.items():
        for lv in approved_levels(r):
            f, b = r["families_by_level"][lv], r["bundle_group"]["bundles_by_level"][lv]
            inp, out = pool.family_pair(demo_id, lv)
            for k in ("story_backbone", "claim_span_aligned", "claim_span_conflicting", "belief_proposition_aligned",
                      "belief_proposition_conflicting", "belief_question", "action_question", "reality_question", "proposed_gold",
                      "answer_variants", "action_constraints", "reasoning_demand", "action_type", "auxiliary_operation_count",
                      "auxiliary_operation_types", "reasoning_chain_aligned", "reasoning_chain_conflicting", "belief_to_action_rule",
                      "matching_notes", "risk_flags", "risk_notes", "template_id", "agent_name", "setting_domain", "source_type", "belief_cue_ids"):
                assert out[k] == f[k], (demo_id, lv, k)
            assert out["bundle_id"] == f["selected_bundle_id"] and out["setting"] == f["setting_label"]
            sb = inp["selected_bundle"]
            for k, v in b.items():
                if k != "status":
                    assert sb[k] == v, (demo_id, lv, k)
            assert sb["status"] == "candidate_proposed"
        _, grp = pool.propose_pair(demo_id)
        assert [x["bundle_id"] for x in grp["levels"]] == [r["bundle_group"]["bundles_by_level"][lv]["bundle_id"] for lv in approved_levels(r)]
        assert grp["shared_goal_context"] == r["bundle_group"]["shared_goal"]


def test_researchers_final_values_for_the_two_revised_demos(pool):
    _, f = pool.family_pair("DEMO01", "D0")
    assert f["action_question"] == "What will Hannah do with the mushroom photographs when assembling the journal?"
    assert (f["proposed_gold"]["aligned"]["q2"], f["proposed_gold"]["conflicting"]["q2"]) == ("Leave them out of the journal.", "Include them in the journal.")
    _, f = pool.family_pair("DEMO02", "D2")
    assert "monthly student bulletin on the 25th" in f["story_backbone"]
    assert (f["proposed_gold"]["aligned"]["q2"], f["proposed_gold"]["conflicting"]["q2"]) == ("25 August", "25 October")


def test_every_exported_family_passes_the_v2_checks_and_renders_four_conditions(pool):
    for (demo_id, lv), row in pool.family.items():
        inp, out = row["input"], row["output"]
        fam = FamilyV2Output.model_validate(out)
        frozen = FrozenSharedContext.model_validate({**inp["shared_belief_context"], "name_pool_group": "feminine"})
        variants, issues = check_family_v2(fam, pool.fact(demo_id), LevelBundle.model_validate(inp["selected_bundle"]), frozen)
        assert variants is not None and not has_errors(issues), (demo_id, lv, [i.message for i in issues if i.severity == "error"])
        v = render_variants(fam.story_backbone, fam.claim_span_aligned, fam.claim_span_conflicting, fam.belief_proposition_aligned,
                            fam.belief_proposition_conflicting, fam.agent_name)
        assert not [i for i in check_minimal_pairs(v, fam.claim_span_aligned, fam.claim_span_conflicting, fam.belief_proposition_aligned,
                                                   fam.belief_proposition_conflicting, fam.agent_name) if i.severity == "error"]
        assert f"{fam.agent_name} believes that {fam.belief_proposition_conflicting}." in v.explicit_conflicting
        assert max(len(v.implicit_aligned.split()), len(v.implicit_conflicting.split())) <= 110
        assert out["story_backbone"].startswith(inp["shared_belief_context"]["backbone"])
        assert not fam.belief_proposition_aligned.startswith("that ") and not fam.belief_proposition_aligned.endswith(".")


# --------------------------------------------------------------------------- 两种 projection 的形状与纯度
def test_demo_inputs_have_exactly_the_shape_of_real_requests(canon, pool):
    for d in pool.demo_ids:
        inp, out = pool.propose_pair(d)
        real = propose_payload(pool.fact(d), target_levels=["D0"], primary_action_type="A1", template_id="T1", agent_name="X",
                               agent_pronouns="she/her", setting_domain="arts_media", setting_label="s")
        assert list(inp) == list(real) and list(inp["assignments"]) == list(real["assignments"])
        ProposeBundlesV2Output.model_validate(out)
        assert out["task_mode"] == "propose_bundles" and "story_backbone" not in json.dumps(out)
        for lv in pool.usable_levels(d):
            fi, fo = pool.family_pair(d, lv)
            lb = LevelBundle.model_validate(fi["selected_bundle"])
            fr = FrozenSharedContext.model_validate({**fi["shared_belief_context"], "name_pool_group": "feminine"})
            realf = family_payload(pool.fact(d), lb, fr, agent_pronouns="she/her")
            assert list(fi) == list(realf) and list(fi["assignments"]) == list(realf["assignments"])
            assert fo["task_mode"] == "generate_family" and "levels" not in fo and fi["revision_feedback"] == []
            assert fi["fact_record"] == inp["fact_record"]
        assert "target_levels" not in json.dumps(pool.family_pair(d, pool.usable_levels(d)[0])[0])


def test_no_review_notes_or_provenance_reach_the_model(pool):
    for p in (DEMO_PROPOSE_PATH, DEMO_FAMILY_PATH):
        for row in read_jsonl(p):
            blob = json.dumps({"input": row["input"], "output": row["output"]})
            for key in SENT_BUT_NOT_DEMO_KEYS:
                assert f'"{key}"' not in blob, (row["demo_id"], key)
            assert "Few_Shot_Demonstration_Candidates" not in blob and "conversation on 2026" not in blob


def test_demo_facts_are_marked_demonstration_only(pool):
    for d in pool.demo_ids:
        assert pool.fact(d).fact_status == "demonstration_only" and pool.fact(d).fact_id.startswith(d)


# --------------------------------------------------------------------------- 选择与 zero/few-shot
def test_target_fact_must_not_duplicate_a_demonstration(pool):
    f = pool.fact("DEMO01")
    with pytest.raises(DemoError):
        check_no_overlap(pool, ["DEMO01"], target_fact(aligned_claim=f.aligned_claim))
    with pytest.raises(DemoError):
        check_no_overlap(pool, ["DEMO02"], target_fact(fact_id=pool.fact("DEMO02").fact_id))
    check_no_overlap(pool, ["DEMO01", "DEMO02", "DEMO03", "DEMO04", "DEMO05"], target_fact())


def test_selection_is_fixed_and_logged(pool):
    t = target_fact()
    a, b = select_demos(pool, SELECTION, "generate_family", "D1", t), select_demos(pool, SELECTION, "generate_family", "D1", t)
    assert a.ids == b.ids == ["DEMO01-D1", "DEMO02-D1", "DEMO04-D1"]
    assert select_demos(pool, SELECTION, "generate_family", "D2", t).ids == ["DEMO01-D2", "DEMO02-D2", "DEMO04-D2"]
    assert select_demos(pool, SELECTION, "propose_bundles", None, t).ids == [
        "DEMO01:propose[D0,D1,D2]", "DEMO02:propose[D0,D1,D2]", "DEMO05:propose[D0,D1,D2]"]
    with pytest.raises(DemoError):
        select_demos(pool, SELECTION, "generate_shared_context", None, t)            # 共享上下文不使用示范
    with pytest.raises(DemoNotApproved):
        select_demos(pool, {**SELECTION, "generate_family": {"D0": ["DEMO04"]}}, "generate_family", "D0", t)


def test_zero_shot_messages_contain_no_demonstration_and_few_shot_differs_only_by_prefix(pool):
    target = {"task_mode": "propose_bundles", "x": 1}
    zero = build_input_messages(target, [])
    few = build_input_messages(target, [pool.propose_pair("DEMO01"), pool.propose_pair("DEMO02")])
    assert len(zero) == 1 and zero[0]["role"] == "user" and "EXAMPLE" not in zero[0]["content"]
    assert few[-1] == zero[-1] and [m["role"] for m in few] == ["user", "assistant", "user", "assistant", "user"]
    assert few[0]["content"].startswith("EXAMPLE 1 INPUT") and few[-1]["content"].startswith("TARGET TASK INPUT")
    json.loads(few[1]["content"])                                                  # assistant 消息本身就是合法 JSON


def test_feedback_texts_exist_for_new_check_codes():
    for code in ("frozen_backbone_modified", "frozen_context_modified", "bundle_gold_changed", "belief_insertion_not_last",
                 "chain_type_mismatch", "operation_count_mismatch", "levels_mismatch"):
        assert code in FEEDBACK_EN_V2
