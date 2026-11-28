"""示范转换与 projection 的离线测试：无信息丢失、仅批准等级可注入、zero-shot 无示范、两种 projection 不混入错误内容。"""
from __future__ import annotations

import json

import pytest

from common import DEMO_JSONL_PATH, DEMO_MD_PATH, DEMO_META_PATH, DEMO_REVIEW_PATH, read_jsonl
from demos import (
    APPROVED_ONLY, PREVIEW_STATUSES, DemoError, DemoNotApproved, DemoPool, check_no_overlap, convert, parse_markdown, select_demos,
)
from llm_client import build_input_messages
from pipeline_v2 import FEEDBACK_EN_V2
from render_pairs import check_minimal_pairs, render_variants
from schemas import KnowledgeRecord
from schemas_v2 import FamilyV2Output, FrozenSharedContext, LevelBundle, ProposeBundlesV2Output
from v2_mock import deep

SELECTION = {"propose_bundles": ["DEMO01", "DEMO02", "DEMO05"],
             "generate_family": {"D0": ["DEMO01", "DEMO02", "DEMO03"], "D1": ["DEMO01", "DEMO02", "DEMO04"], "D2": ["DEMO01", "DEMO02"]}}


@pytest.fixture(scope="module")
def converted():
    records, items, prov = convert(DEMO_MD_PATH, DEMO_META_PATH, DEMO_REVIEW_PATH)
    return records, items


@pytest.fixture(scope="module")
def rec(converted):
    return {r["demo_id"]: r for r in converted[0]}


def approve_all(records, *, keep_pending=(("DEMO05", "D2"), ("DEMO04", "D0"), ("DEMO04", "D2"))):
    """把非 excluded 的等级都标为 approved（测试用），但保留 plan 4.1 里"仅审核通过时"才用的 pending 等级。"""
    recs = deep(records)
    for r in recs:
        for lv, st in r["review"]["level_status"].items():
            if st != "excluded":
                r["review"]["level_status"][lv] = "pending_review" if (r["demo_id"], lv) in keep_pending else "approved"
    return DemoPool(recs)


# --------------------------------------------------------------------------- 转换
def test_parser_finds_all_five_groups_and_levels():
    parsed = parse_markdown(DEMO_MD_PATH.read_text(encoding="utf-8"))
    assert list(parsed) == ["DEMO01", "DEMO02", "DEMO03", "DEMO04", "DEMO05"]
    assert {k: sorted(v.levels) for k, v in parsed.items()} == {k: ["D0", "D1", "D2"] for k in parsed}


def test_conversion_has_no_program_check_errors(converted):
    assert [i for i in converted[1] if i["kind"] == "check_error"] == []


def test_jsonl_on_disk_is_up_to_date(converted):
    """磁盘上的 generation_demos_v1.jsonl 必须等于当前 Markdown + meta + review 的转换结果（防止 Markdown 改了没重新转换）。"""
    assert read_jsonl(DEMO_JSONL_PATH) == json.loads(json.dumps(converted[0]))


def test_no_information_loss_numbers_dates_branches(rec):
    d1 = rec["DEMO01"]["bundle_group"]["levels"]
    assert (d1["D1"]["aligned_action_gold"], d1["D1"]["conflicting_action_gold"]) == ("9 photographs", "14 photographs")
    assert (d1["D2"]["aligned_action_gold"], d1["D2"]["conflicting_action_gold"]) == ("3 pages", "4 pages")
    assert [s["output"] for s in d1["D2"]["reasoning_chain_aligned"]][0] == "9 photographs"
    assert d1["D2"]["reasoning_chain_conflicting"][0]["input"] == "5 + 4 + 5"
    d2 = rec["DEMO02"]["bundle_group"]["levels"]
    assert (d2["D1"]["aligned_action_gold"], d2["D1"]["conflicting_action_gold"]) == ("23 September", "30 October")
    assert d2["D0"]["aligned_action_gold"] == "Earlier" and d2["D0"]["conflicting_action_gold"] == "Later"
    d3 = rec["DEMO03"]["bundle_group"]["levels"]
    assert (d3["D0"]["aligned_action_gold"], d3["D0"]["conflicting_action_gold"]) == ("Zoom out", "Zoom in")
    d5 = rec["DEMO05"]["bundle_group"]["levels"]
    assert d5["D2"]["action_type"] == "A4" and rec["DEMO05"]["assigned_slots"]["primary_action_type"] == "A1"


def test_researchers_final_q2_and_backbones_are_the_baseline(rec):
    fam = rec["DEMO01"]["families_by_level"]["D0"]
    assert fam["action_question"] == "What will Hannah do with the mushroom photographs when assembling the journal?"
    assert "devoted exclusively to plants" in fam["story_backbone"] and "sleeve" not in fam["story_backbone"]
    assert "sleeve" not in json.dumps(rec["DEMO01"]["bundle_group"])          # 旧的 0/1 sleeve 设计没有残留
    f2 = rec["DEMO02"]["families_by_level"]["D2"]
    assert "monthly student bulletin on the 25th" in f2["story_backbone"]       # 月报版 backbone
    assert (f2["proposed_gold"]["aligned"]["q2"], f2["proposed_gold"]["conflicting"]["q2"]) == ("25 August", "25 October")
    assert "Monday" not in json.dumps(rec["DEMO02"]["bundle_group"]["levels"]["D2"])


def test_stale_markdown_stories_are_not_used(rec):
    for demo_id, lv in (("DEMO01", "D0"), ("DEMO02", "D2")):
        assert rec[demo_id]["story_rebuild_check"][lv]["md_aligned_matches"] is False      # Markdown 旧故事被检出不同
    for demo_id, r in rec.items():
        for lv, d in r["story_rebuild_check"].items():
            assert d["rebuilt_words"] <= 110
            if (demo_id, lv) not in {("DEMO01", "D0"), ("DEMO02", "D2")}:
                assert d["md_aligned_matches"] and d["md_conflicting_matches"], (demo_id, lv)


def test_levels_are_rendered_only_by_replacing_claims_and_inserting_the_fixed_sentence(rec):
    for demo_id, r in rec.items():
        sc = FrozenSharedContext.model_validate(r["shared_belief_context"])
        for lv, fam in r["families_by_level"].items():
            v = render_variants(fam["story_backbone"], sc.claim_span_aligned, sc.claim_span_conflicting,
                                sc.belief_proposition_aligned, sc.belief_proposition_conflicting, sc.agent_name)
            assert not [i for i in check_minimal_pairs(v, sc.claim_span_aligned, sc.claim_span_conflicting,
                                                       sc.belief_proposition_aligned, sc.belief_proposition_conflicting, sc.agent_name)
                        if i.severity == "error"]
            assert f"{sc.agent_name} believes that {sc.belief_proposition_conflicting}." in v.explicit_conflicting
            assert fam["story_backbone"].startswith(sc.backbone)           # 每个等级都完整复用同一个共享 backbone
            assert not sc.belief_proposition_aligned.startswith("that ") and not sc.belief_proposition_aligned.endswith(".")


def test_excluded_levels_are_archived_not_projected(rec):
    r = rec["DEMO03"]
    assert set(r["families_by_level"]) == {"D0"} and set(r["archived_levels_raw"]) == {"D1", "D2"}
    assert set(r["bundle_group"]["levels"]) == {"D0"}


def test_researcher_notes_are_provenance_only(rec):
    assert rec["DEMO01"]["review"]["researcher_notes"]["D1"]
    pool = approve_all([rec[k] for k in rec])
    blob = json.dumps([pool.propose_pair(d) for d in rec] + [pool.family_pair(d, lv) for d in rec for lv in pool.usable_levels(d, APPROVED_ONLY)])
    for d in rec.values():
        for note in d["review"]["researcher_notes"].values():
            assert note and note not in blob
    assert "researcher_notes" not in blob and "Researcher review notes" not in blob


# --------------------------------------------------------------------------- 审核状态与 projection
def test_only_approved_levels_can_be_injected(rec):
    pool = DemoPool([deep(r) for r in rec.values()])
    with pytest.raises(DemoNotApproved):
        pool.family_pair("DEMO01", "D1")                       # 'proposed' 不等于 approved
    with pytest.raises(DemoNotApproved):
        pool.propose_pair("DEMO01")                            # 没有任何 approved 等级
    assert pool.propose_pair("DEMO01", PREVIEW_STATUSES)       # 只有预览才允许 proposed
    with pytest.raises(DemoNotApproved):
        pool.family_pair("DEMO03", "D1", PREVIEW_STATUSES)     # excluded 永远不可用


def test_selection_refuses_unapproved_demos_in_real_runs(rec):
    pool = DemoPool([deep(r) for r in rec.values()])
    target = KnowledgeRecord.model_validate(deep(rec["DEMO01"]["locked_fact"]) | {"fact_id": "K50", "aligned_claim": "A.", "conflicting_claim": "B."})
    with pytest.raises(DemoNotApproved):
        select_demos(pool, SELECTION, "generate_family", "D1", target, APPROVED_ONLY)


def test_propose_projection_has_levels_and_no_story_text(rec):
    pool = approve_all([rec[k] for k in rec])
    inp, out = pool.propose_pair("DEMO05")
    ProposeBundlesV2Output.model_validate(out)
    assert inp["task_mode"] == "propose_bundles" and inp["target_levels"] == ["D0", "D1"]       # 部分示范明确覆盖的等级（D2 未批准/pending）
    assert [lv["reasoning_demand"] for lv in out["levels"]] == inp["target_levels"]
    blob = json.dumps(out)
    for forbidden in ("story_backbone", "{{CLAIM_SPAN}}", "{{BELIEF_INSERTION}}", "claim_span", "belief_proposition"):
        assert forbidden not in blob
    assert "shared_belief_context" not in json.dumps(inp)


def test_family_projection_is_a_renderable_family_with_frozen_context(rec):
    pool = approve_all([rec[k] for k in rec])
    inp, out = pool.family_pair("DEMO02", "D2")
    FamilyV2Output.model_validate(out)
    assert inp["task_mode"] == "generate_family" and inp["selected_bundle"]["reasoning_demand"] == "D2"
    assert out["story_backbone"].startswith(inp["shared_belief_context"]["backbone"])
    assert out["story_backbone"].count("{{CLAIM_SPAN}}") == 1 and out["story_backbone"].count("{{BELIEF_INSERTION}}") == 1
    assert "target_levels" not in inp and "reviewed" not in json.dumps(inp).lower()
    # 示范输入的形状与真实请求一致（由同一个 payload 构造函数生成）
    from prompts_v2 import family_payload
    real = family_payload(pool.fact("DEMO02"), LevelBundle.model_validate(inp["selected_bundle"]),
                          FrozenSharedContext.model_validate({**inp["shared_belief_context"], "name_pool_group": "feminine"}),
                          agent_pronouns="she/her")
    assert list(real) == list(inp) and list(real["assignments"]) == list(inp["assignments"])


def test_demo_levels_are_not_mixed_across_modes(rec):
    pool = approve_all([rec[k] for k in rec])
    _, fam = pool.family_pair("DEMO01", "D1")
    assert fam["task_mode"] == "generate_family" and "levels" not in fam
    _, grp = pool.propose_pair("DEMO01")
    assert grp["task_mode"] == "propose_bundles" and "story_backbone" not in grp


def test_target_fact_must_not_duplicate_a_demonstration(rec):
    pool = approve_all([rec[k] for k in rec])
    same_claim = pool.fact("DEMO01").model_copy(update={"fact_id": "K77"})
    with pytest.raises(DemoError):
        check_no_overlap(pool, ["DEMO01"], same_claim)
    same_id = pool.fact("DEMO02").model_copy(update={"aligned_claim": "Other.", "conflicting_claim": "Else."})
    with pytest.raises(DemoError):
        check_no_overlap(pool, ["DEMO02"], same_id)
    check_no_overlap(pool, ["DEMO01", "DEMO02", "DEMO05"], KnowledgeRecord.model_validate(
        deep(rec["DEMO01"]["locked_fact"]) | {"fact_id": "K31", "aligned_claim": "X.", "conflicting_claim": "Y."}))


def test_selection_is_fixed_and_logged(rec):
    pool = approve_all([rec[k] for k in rec])
    target = KnowledgeRecord.model_validate(deep(rec["DEMO01"]["locked_fact"]) | {"fact_id": "K31", "aligned_claim": "X.", "conflicting_claim": "Y."})
    a = select_demos(pool, SELECTION, "generate_family", "D1", target)
    b = select_demos(pool, SELECTION, "generate_family", "D1", target)
    assert a.ids == b.ids == ["DEMO01-D1", "DEMO02-D1", "DEMO04-D1"]
    assert select_demos(pool, SELECTION, "propose_bundles", None, target).ids == ["DEMO01:propose[D0,D1,D2]", "DEMO02:propose[D0,D1,D2]", "DEMO05:propose[D0,D1]"]
    with pytest.raises(DemoError):
        select_demos(pool, SELECTION, "generate_shared_context", None, target)          # 共享上下文不使用示范


def test_zero_shot_messages_contain_no_demonstration_and_few_shot_differs_only_by_prefix(rec):
    pool = approve_all([rec[k] for k in rec])
    target = {"task_mode": "propose_bundles", "x": 1}
    zero = build_input_messages(target, [])
    few = build_input_messages(target, [pool.propose_pair("DEMO01"), pool.propose_pair("DEMO02")])
    assert len(zero) == 1 and zero[0]["role"] == "user" and "EXAMPLE" not in zero[0]["content"]
    assert few[-1] == zero[-1] and len(few) == 5
    assert [m["role"] for m in few] == ["user", "assistant", "user", "assistant", "user"]
    assert few[0]["content"].startswith("EXAMPLE 1 INPUT") and few[-1]["content"].startswith("TARGET TASK INPUT")


def test_feedback_texts_exist_for_new_check_codes():
    for code in ("frozen_backbone_modified", "frozen_context_modified", "bundle_gold_changed", "belief_insertion_not_last",
                 "chain_type_mismatch", "operation_count_mismatch", "levels_mismatch"):
        assert code in FEEDBACK_EN_V2
