import json

import pytest

from core.common import read_jsonl
from social_v3 import generation_request as gr

CFG = gr.load_config()
ROWS = {r["fact_id"]: r for r in read_jsonl(CFG.candidates)}
FAMILY = gr.load_demos(CFG)[0][1]


def test_pool_has_50_records_without_researcher_fields():
    assert len(ROWS) == 50
    for r in ROWS.values():
        assert not any(k.endswith("_zh") and k != "topic_zh" for k in r)
    assert ROWS["V3_E3_2"]["world_value"] == "Édouard Manet"
    assert ROWS["V3_E3_2"]["alternative_aliases"] == ["Claude Monet", "Monet"]


@pytest.mark.parametrize("fact_id", sorted(ROWS))
def test_every_request_is_whitelisted(fact_id):
    body = gr.build_request(CFG, fact_id)
    users = [json.loads(m["content"]) for m in body["input"] if m["role"] == "user"]
    assert [u["fact_id"] for u in users] == ["K28", "DEV_MERCURY", fact_id]
    assert all(tuple(u) == gr.INPUT_FIELDS for u in users[:2])
    controls = users[-1].pop("generation_controls", {})
    assert tuple(users[-1]) == gr.INPUT_FIELDS and set(controls) <= set(gr.CONTROL_FIELDS)
    assert "note_zh" not in json.dumps(body)
    assert users[-1]["agent_name"] != users[-1]["knower_name"]


def test_instructions_are_the_prompt_file_with_both_openings_once():
    text = gr.build_request(CFG, "V3_A5_1")["instructions"]
    assert text == CFG.prompt.read_text(encoding="utf-8")
    assert text.count("**T6 opening example**") == 1
    assert text.count("**T7 opening example**") == 1


def test_extra_record_fields_never_reach_the_request():
    record = {**ROWS["V3_A5_1"], **gr.assign_names(CFG, 1), "s1_sketch_zh": "SECRET", "note": "SECRET"}
    assert "SECRET" not in json.dumps(gr.whitelist(record))


def test_revision_request_keeps_base_and_rejects_researcher_notes():
    base = gr.build_request(CFG, "V3_A5_1")
    body = gr.build_revision_request(CFG, "V3_A5_1", FAMILY, ["s1: the arrangement is not fixed."])
    assert body["input"][:len(base["input"])] == base["input"]
    with pytest.raises(gr.RequestError):
        gr.build_revision_request(CFG, "V3_A5_1", FAMILY, ["请柬已印，按图案配桌饰"])


def test_setting_is_chosen_by_the_generator_not_supplied():
    assert not any("setting" in r for r in ROWS.values())
    body = gr.build_request(CFG, "V3_A5_1")
    assert "setting" not in gr.INPUT_FIELDS
    assert "setting" in body["text"]["format"]["schema"]["$defs"]["CandidateFamily"]["required"]
    assert "## Setting selection" in body["instructions"]
    demo_outputs = [json.loads(m["content"])["result"] for m in body["input"] if m["role"] == "assistant"]
    assert [o["setting"] for o in demo_outputs] == ["A student union organising a party for a national holiday.",
                                                   "A solar system scavenger hunt at a science museum."]


def test_generator_reasoning_effort_and_output_limit():
    body = gr.build_request(CFG, "V3_A5_1")
    assert body["reasoning"] == {"effort": "high"} and body["max_output_tokens"] == 32000


def test_demo_fact_cannot_be_a_target():
    with pytest.raises(gr.RequestError):
        gr.build_request(CFG, "K28")


def test_names_are_deterministic_and_cycle_through_pool():
    used = [n for p in range(1, 11) for n in (gr.assign_names(CFG, p)["agent_name"], gr.assign_names(CFG, p)["knower_name"])]
    assert len(set(used)) == 20
    assert gr.assign_names(CFG, 3) == gr.assign_names(CFG, 3)


def test_controls_are_separate_from_locked_inputs_and_reach_both_request_kinds():
    target = lambda body: json.loads(body["input"][4]["content"])
    base = gr.build_request(CFG, "V3_C3_1")
    revision = gr.build_revision_request(CFG, "V3_C3_1", FAMILY, ["s1: fix the goal."])
    assert CFG.prompt.name == "generator_model_prompt_v3_2.md"
    for body in (base, revision):
        assert body["instructions"] == CFG.prompt.read_text(encoding="utf-8")
        assert target(body)["generation_controls"]["preferred_setting_category"] == "children's crafts and play"
    assert "generation_controls" not in gr.target_inputs(CFG, "V3_C3_1")


def test_allocation_covers_the_pool_with_known_categories():
    for fact_id in ROWS:
        assert gr.generation_controls(CFG, fact_id)["preferred_setting_category"] in gr.SETTING_CATEGORIES
    assert "avoid_settings" not in gr.generation_controls(CFG, "V3_B2_1")


def test_batch_revision_instructions_build_valid_requests():
    table = json.loads((CFG.prompt.parent / "revision_instructions_batch1.json").read_text(encoding="utf-8"))
    for fact_id, issues in table.items():
        body = gr.build_revision_request(CFG, fact_id, FAMILY, issues)
        assert json.loads(body["input"][-1]["content"])["revision_feedback"] == issues
