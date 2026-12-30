"""v3 离线验收：全部用模拟接口，不联网。"""
import copy
import json
import socket

import pytest

from core.common import read_jsonl
from social_v3 import calibrate, evaluate, mock, pool, render, review, scoring, stages
from social_v3.api import BudgetExceeded, Gateway
from social_v3.generation_request import load_config
from social_v3.settings import Run, StageError, load_settings, rows

CFG = load_config()
SETTINGS = load_settings()
SAMPLES = {r["inputs"]["fact_id"]: r for r in read_jsonl(CFG.samples)}


@pytest.fixture(autouse=True)
def _no_network(monkeypatch):
    def boom(*a, **k):
        raise RuntimeError("no network in tests")
    monkeypatch.setattr(socket.socket, "connect", boom)


def family(fid="K28"):
    r = SAMPLES[fid]
    return r["inputs"], copy.deepcopy(r["output"])


def codes(inp, out, level="error"):
    return {i.code for i in render.check_family(inp, out) if i.level == level}


@pytest.mark.parametrize("fid", sorted(SAMPLES))
def test_samples_render_to_expected_counts(fid):
    inp, out = family(fid)
    assert codes(inp, out) == set()
    out["setting"] = "ZZSETTINGMARKER"
    table = render.render_family(inp, out)
    stories = {(r["ending"], r["alignment"], r["explicitness"], r["cue"]) for r in table if r["ending"] in ("S0", "S1", "S2")}
    probes = [r for r in table if r["ending"] == "probe"]
    assert (len(stories), len(table) - len(probes), len(probes)) == (20, 77, 2)
    assert all(r["gold"] is None for r in probes)
    assert not any("{{" in (r["story"] or "") for r in table)
    assert not any("ZZSETTINGMARKER" in (r["story"] or "") + r["question"] for r in table)


def test_alignment_only_changes_claim_and_probe_drops_background_sentence():
    inp, out = family()
    a = render.story(inp, out, "S1", "aligned", "explicit", "source")
    c = render.story(inp, out, "S1", "conflicting", "explicit", "source")
    assert a.replace(inp["claim_aligned"], inp["claim_conflicting"]) == c
    probe = render.story(inp, out, "probe", "conflicting", "implicit", None)
    assert "has not seen" not in probe and "Daniel texts Mira:" in probe and out["s2"]["message"] in probe
    assert render.render_s2(*family("K13"), "source").endswith('"')            # 空回复
    assert "Henry" in family("K15")[1]["s2"]["lead"] and family("DEV_MERCURY")[1]["s2"]["setup"]


def test_checks_locate_deliberate_damage():
    inp, out = family()
    out["shared_prefix"] = out["shared_prefix"].replace("{{BELIEF_INSERTION}}", "")
    assert "prefix_slots" in codes(inp, out)
    inp, out = family()
    out["s0"]["action"] += " Daniel, " + out["knower_cue_source"] + ", is there."
    assert "cue_outside_slot" in codes(inp, out)
    inp, out = family()
    out["s2"]["q2"], out["s2"]["q2k"] = out["s2"]["q2k"], out["s2"]["q2"]
    assert "actor_swapped" in codes(inp, out)
    inp, out = family()
    out["s0"]["action"] += " The date is 3 October."
    assert "value_leak" in codes(inp, out, "warning")
    inp, out = family()
    table = render.render_family(inp, out)
    table[-1]["gold"] = "3 October"
    next(r for r in table if r["ending"] == "S2")["story"] += " x"
    assert {"tampered_gold", "tampered_story"} <= {i.code for i in render.verify_rendered(inp, out, table)}


def test_judge_payloads_hide_answers_in_isolated_phase_and_calibration_text():
    inp, out = family()
    for p in review.isolated_payloads(inp, out):
        assert "gold" not in json.dumps(p) and "3 October" not in json.dumps(p)
    body = review.judge_body(SETTINGS["judges"][0], mock.Path(CFG.prompt).parent / "evaluation_rubric_v3_draft.md",
                             review.informed_payload(inp, out))
    assert "Calibration" not in body["messages"][0]["content"] and "C11:" in body["messages"][0]["content"]


def test_cue_support_is_rated_in_isolation_one_cue_at_a_time():
    inp, out = family()
    payloads = review.cue_payloads(inp, out)
    assert len(payloads) == 4
    for p in payloads:
        cue = p["required"][0]["cue"]
        other = "source" if cue == "experience" else "experience"
        assert [r["criterion"] for r in p["required"]] == ["C3"]
        assert out["knower_cue_" + cue] in p["story"] and out["knower_cue_" + other] not in p["story"]
        assert p["verified_fact"] == inp["claim_aligned"] and "gold" not in json.dumps(p) and "questions" not in p
    assert not any(r["criterion"] == "C3" for r in review.informed_payload(inp, out)["required"])


def test_pinned_judges_disable_fallbacks():
    inp, out = family()
    payload = review.isolated_payloads(inp, out)[0]
    rubric = mock.Path(CFG.prompt).parent / "evaluation_rubric_v3_draft.md"
    pins = {j["id"]: review.judge_body(j, rubric, payload).get("provider") for j in SETTINGS["judges"]}
    assert pins["deepseek"] == {"order": ["DeepInfra"], "allow_fallbacks": False}
    assert pins["kimi"] == {"order": ["Moonshot AI"], "allow_fallbacks": False}


def test_judge_disagreement_and_missing_ratings_go_to_review():
    def row(judge, rating):
        ratings = [{"criterion": c, "ending": "S0", "cue": "none", "rating": "3" if c in review.NUMERIC else "Pass",
                    "evidence": "", "issue": "", "alternative": "", "affected_module": ""}
                   for c in set(review.ISOLATED["S0"]) | set(review.INFORMED["S0"])]
        ratings[0]["rating"] = rating or ratings[0]["rating"]
        return {"label": "x", "judge": judge, "ok": True, "ratings": ratings}
    assert review.summarize([row("a", None), row("b", None)], "x", ["a", "b"])["S0"]["provisional"] == "provisional_pass"
    assert review.summarize([row("a", None), row("b", "Unclear")], "x", ["a", "b"])["S0"]["provisional"] == "review"
    assert review.summarize([row("a", None)], "x", ["a", "b"])["S0"]["provisional"] == "review"


def test_offline_end_to_end_and_unadjudicated_material_cannot_freeze(tmp_path):
    result = mock.selftest(CFG, SETTINGS, tmp_path)
    assert (result["families"], result["requests_per_config"], result["total_requests"]) == (5, 395, 2765)
    run = Run({**SETTINGS, "development_facts": []}, "_selftest", tmp_path)
    for q in rows(run.frozen / "requests.jsonl"):
        assert set(q) == {"request_id", "messages"} and len(q["messages"]) == 1
        text = q["messages"][0]["content"]
        assert not any(s in text for s in ("gold", "K28", "DEV_MERCURY", "http", "conflicting"))
    with pytest.raises(StageError, match="已经冻结"):
        stages.freeze(CFG, run)
    gateway = Gateway(run, 1000, post=mock.mock_post)
    assert evaluate.evaluate(run, gateway, 1)["sent"] == 0                   # 续跑不重复发送
    assert "模拟数据" in (run.dir / "report.md").read_text(encoding="utf-8")

    other = Run(SETTINGS, "pending", tmp_path)
    mock.dev_review_sheet(CFG, other)
    with pytest.raises(StageError, match="未裁决"):
        stages.freeze(CFG, other)


@pytest.mark.parametrize("n,total", [(17, 9401), (20, 11060), (25, 13825), (30, 16590)])
def test_frozen_size_and_request_totals(n, total, tmp_path):
    run = Run({**SETTINGS, "development_facts": []}, "r", tmp_path)
    inp, out = family()
    for i in range(n):
        fact = {"fact_id": f"X{i}", "priority": i, "inputs": {**inp, "fact_id": f"X{i}"},
                "aliases": {"world": [inp["world_value"]], "alternative": [inp["alternative_value"]]}}
        stages.append(run.locked, fact)
        stages.append(run.generations, {"fact_id": f"X{i}", "revision": 0, "output": out})
    stages.export_review(run)
    table = pool.read_csv(run.queue)
    for r in table:
        r.update(decision="pass", reviewer="t", knower_cue_control_feasible="y", same_knower_as_s1="y", exploration_feasible="y")
    pool.write_csv(run.queue, stages.QUEUE_COLUMNS, table)
    assert stages.freeze(CFG, run)["n_families"] == n
    assert evaluate.plan(run, None, 1, from_frozen=True)["total_requests"] == total == evaluate.plan(run, n, 1)["total_requests"]


def test_lock_needs_ready_decision(tmp_path):
    run = Run(SETTINGS, "r", tmp_path)
    pool.screen(CFG, run)
    table = pool.read_csv(run.screening)
    assert len(table) == 50 and sum(bool(r["markdown_notes"]) for r in table) == 50
    assert pool.lock(CFG, run) == ([], 0)
    table[0]["screening_decision"] = "ready"
    pool.write_csv(run.screening, pool.SCREEN_COLUMNS, table)
    assert pool.lock(CFG, run) == (["V3_A5_1"], 1) and pool.lock(CFG, run) == ([], 1)


def _chat_body():
    return evaluate.body_for(SETTINGS["evaluated"][2], [{"role": "user", "content": "q"}])


def test_budget_stops_before_sending_and_unknown_price_is_refused(tmp_path):
    sent = []
    run = Run(SETTINGS, "r", tmp_path)
    gateway = Gateway(run, 0.000001, post=lambda *a: sent.append(1))
    with pytest.raises(BudgetExceeded):
        gateway.chat(_chat_body())
    with pytest.raises(BudgetExceeded, match="价格未知"):
        gateway.price("some/unpriced-model")
    assert not sent
    with pytest.raises(StageError):
        Gateway(run, None)


def test_retry_truncation_route_and_mode_flags(tmp_path):
    run = Run(SETTINGS, "r", tmp_path)
    replies = [(429, {"error": "slow down"}), (200, {"provider": "Other", "choices": [
        {"message": {"content": "x"}, "finish_reason": "length"}]})]
    gateway = Gateway(run, 10, post=lambda *a: replies.pop(0), sleep=lambda _: None)
    result = gateway.chat(_chat_body())
    assert result["status"] == "truncated" and len(result["attempts"]) == 2
    model = SETTINGS["evaluated"][2]
    assert not evaluate.routed_ok(model, result)
    assert evaluate.mode_check(model, {"usage": {"completion_tokens_details": {"reasoning_tokens": 9}}}) == "mismatch"
    assert evaluate.mode_check(model, {"usage": {}}) == "unconfirmed"


def test_scoring_is_exact_not_substring():
    aliases = {"world": ["Édouard Manet", "Manet"], "alternative": ["Claude Monet", "Monet"]}
    assert scoring.classify("edouard manet.", aliases) == "W"
    assert scoring.classify("Monet", aliases) == "F"
    assert scoring.classify("Manet or Monet", aliases) is None
    assert scoring.classify("not sure", aliases) == "unsure"
    assert scoring.classify("November 9", {"world": ["3 October"], "alternative": ["9 November"]}) == "F"


def test_hand_checked_metrics():
    def r(q, alignment, correct, label, ending="S1", cue="source"):
        return {"fact_id": "f", "ending": ending, "alignment": alignment, "explicitness": "explicit", "cue": cue,
                "question_id": q, "config": "m", "sample": 0, "label": label, "correct": correct}
    table = [r("q1", "aligned", 1, "W"), r("q2", "aligned", 1, "W"), r("q2k", "aligned", 1, "W"), r("q3", "aligned", 1, "W"),
             r("q1", "conflicting", 1, "F"), r("q2", "conflicting", 0, "W"), r("q2k", "conflicting", 1, "W"),
             r("q3", "conflicting", 1, "W")]
    m = scoring.metrics(table)
    assert m["conflict_gap"][0]["q2_aligned_minus_conflicting_pp"] == 100
    assert next(x for x in m["belief_vs_action"] if x["alignment"] == "conflicting")["q1_correct_but_q2_world"] == 1
    assert next(x for x in m["joint_and_cue"] if x["metric"] == "q2_q2k_q3")["accuracy"] == 0.5


def test_calibration_edits_apply_to_current_samples():
    got = calibrate.cases(CFG, sorted(SAMPLES))
    assert [c["case"] for c in got if c["expect"]] == ["N1", "N2", "N3", "N4", "N5"]
    with pytest.raises(StageError):
        calibrate.cases(CFG, [])


def test_settings_forbid_cross_role_models():
    assert len({m["id"] for m in SETTINGS["evaluated"]}) == 7


def test_preflight_generator_uses_development_material_only(tmp_path):
    bodies = []
    mocked = mock.MockOpenAI(family("K30")[1])
    create = mocked.responses.create
    mocked.responses.create = lambda **kw: (bodies.append(kw), create())[1]
    prices = {**SETTINGS["prices"], CFG.model_id: [1.0, 1.0]}
    run = Run({**SETTINGS, "prices": prices}, "r", tmp_path)
    result = evaluate.preflight(run, Gateway(run, 100, post=mock.mock_post, openai_client=mocked), CFG)
    assert json.loads(bodies[0]["input"][-1]["content"])["fact_id"] == "K30"
    assert len(result) == 1 + 3 + 7 and all(r["status"] == "valid" for r in result)
