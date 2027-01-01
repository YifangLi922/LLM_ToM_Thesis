"""v3 离线验收：全部用模拟接口，不联网。"""
import copy
import json
import re
import socket
import threading
import time
from types import SimpleNamespace

import pytest

from core.common import read_jsonl
from social_v3 import calibrate, evaluate, mock, pool, render, review, scoring, stages
from social_v3.api import BudgetExceeded, Gateway
from social_v3.generation_request import build_request, load_config
from social_v3.settings import Run, StageError, append, digest, load_settings, rows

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


def test_cached_reviews_are_recorded_under_the_new_version(tmp_path):
    inp, out = family()
    run = Run(SETTINGS, "r", tmp_path)
    gateway = Gateway(run, 100, post=mock.mock_post)
    rubric = mock.Path(CFG.prompt).parent / "evaluation_rubric_v3_draft.md"
    ids = [j["id"] for j in SETTINGS["judges"]]
    for label in ("v1", "v2"):
        for judge in SETTINGS["judges"]:
            assert review.run_review(gateway, rubric, judge, inp, out, label) == "ok"
    assert len(rows(run.ledger)) == 30
    assert review.summarize(rows(run.reviews), "v2", ids)["S1"]["provisional"] == "provisional_pass"


def test_pinned_judges_disable_fallbacks():
    inp, out = family()
    payload = review.isolated_payloads(inp, out)[0]
    rubric = mock.Path(CFG.prompt).parent / "evaluation_rubric_v3_draft.md"
    pins = {j["id"]: review.judge_body(j, rubric, payload).get("provider") for j in SETTINGS["judges"]}
    assert pins["mistral"] == {"order": ["mistral/zdr"], "allow_fallbacks": False}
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
    assert [c["case"] for c in got if c["expect"]] == ["N1", "N2", "N3", "N4", "N5", "N6"]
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


RUBRIC = mock.Path(CFG.prompt).parent / "evaluation_rubric_v3_draft.md"
CONFIRMED = ["K28", "K30", "K13", "K15", "DEV_MERCURY"]


def answering(rate):
    """按 (payload, 条目) 决定评分的假接口。"""
    def post(url, key, body):
        status, resp = mock.mock_post(url, key, body)
        payload = json.loads(body["messages"][1]["content"])
        ratings = json.loads(resp["choices"][0]["message"]["content"])["ratings"]
        resp["choices"][0]["message"]["content"] = json.dumps({"ratings": rate(payload, ratings)})
        return status, resp
    return post


def test_rubric_text_reaching_judges():
    inp, out = family()
    iso = review.isolated_payloads(inp, out)
    assert iso[0]["person_A"] == inp["agent_name"] and "person_B" not in iso[0]
    assert iso[1]["person_B"] == inp["knower_name"]
    assert all(k not in p for p in iso for k in ("world_value", "verified_fact", "alternative_value"))
    system = lambda p: review.judge_body(SETTINGS["judges"][0], RUBRIC, p)["messages"][0]["content"]
    first, informed = system(iso[1]), system(review.informed_payload(inp, out))
    assert "Pair checks" not in system(review.cue_payloads(inp, out)[0])
    assert "Judge A only" in first and "A remote possibility alone" in first and "Pair checks" not in first
    for text in ("Q3 asks about the real world", "Outside the designated knower cue", "Fail if B has seen", "Pair checks"):
        assert text in informed
    assert "Calibration edits" not in informed and "museum’s astronomy lecturer" not in informed


def test_old_rubric_ratings_do_not_leak_into_a_new_round(tmp_path):
    run = Run(SETTINGS, "r", tmp_path)
    old = tmp_path / "old_rubric.md"
    old.write_text(RUBRIC.read_text(encoding="utf-8").replace("Judge A only.", "Judge A."), encoding="utf-8")
    inp, out = family()
    judge = SETTINGS["judges"][0]
    failing = answering(lambda p, rs: [{**r, "rating": "Fail"} if r["criterion"] == "C2" else r for r in rs])
    review.run_review(Gateway(run, 100, post=failing), old, judge, inp, out, "x")
    used = []
    assert review.run_review(Gateway(run, 100, post=mock.mock_post), RUBRIC, judge, inp, out, "x", used) == "ok"
    assert not any(review.concerning(x) for r in used for x in r["ratings"])
    old_v, new_v = review.rubric_hash(old), review.rubric_hash(RUBRIC)
    assert old_v != new_v
    assert "C2" in review.summarize(rows(run.reviews), "x", [judge["id"]], old_v)["S0"]["concerns"]
    assert review.summarize(rows(run.reviews), "x", [judge["id"]], new_v)["S0"]["provisional"] == "provisional_pass"


def test_cache_is_reused_across_cases_without_losing_ratings(tmp_path):
    run = Run(SETTINGS, "r", tmp_path)
    gateway = Gateway(run, 100, post=mock.mock_post)
    judge = SETTINGS["judges"][0]
    inp, out = family()
    changed = json.loads(json.dumps(out))
    changed["s2"]["message"] = '"A different message."'
    first, second = [], []
    review.run_review(gateway, RUBRIC, judge, inp, out, "a", first)
    sent = len(rows(run.ledger))
    review.run_review(gateway, RUBRIC, judge, inp, changed, "b", second)
    assert 0 < len(rows(run.ledger)) - sent < sent
    assert len(second) == len(first) == 10
    result = review.summarize(rows(run.reviews), "b", [judge["id"]], review.rubric_hash(RUBRIC))
    assert result["S1"]["missing"] == "" and result["S0"]["missing"] == ""


@pytest.mark.parametrize("damage", ["missing", "truncated", "unparseable"])
def test_incomplete_reviews_are_never_counted_as_results(tmp_path, damage):
    def post(url, key, body):
        status, resp = mock.mock_post(url, key, body)
        choice = resp["choices"][0]
        if damage == "truncated":
            choice["finish_reason"] = "length"
        elif damage == "unparseable":
            choice["message"]["content"] = "not json"
        else:
            choice["message"]["content"] = json.dumps({"ratings": json.loads(choice["message"]["content"])["ratings"][1:]})
        return status, resp
    run = Run(SETTINGS, "r", tmp_path)
    path = calibrate.calibrate(CFG, run, Gateway(run, 1000, post=post), CONFIRMED)
    assert {r["outcome"] for r in pool.read_csv(path)} == {"incomplete"}
    with pytest.raises(StageError):
        calibrate.seal(run)
    label = rows(run.reviews)[0]["label"]
    ids = [j["id"] for j in SETTINGS["judges"]]
    assert review.summarize(rows(run.reviews), label, ids, review.rubric_hash(RUBRIC))["S0"]["provisional"] == "review"


def test_chunked_judge_and_later_pass_cannot_hide_earlier_fail(tmp_path):
    inp, out = family()
    deepseek = SETTINGS["retired_judges"][0]
    plan = review.plan_payloads(deepseek, inp, out)
    assert len(plan) == 13 and all(p["phase"] != "informed" or len(p["stories"]) <= 10 for p in plan)
    assert [(r["criterion"], r["ending"]) for r in plan[-1]["required"]] == [
        (c, e) for e in ("S0", "S1", "S2") for c in ("C7", "C11")]
    fail_in_chunk = answering(lambda p, rs: [
        {**r, "rating": "Fail", "issue": "chunk problem"}
        if p.get("task") != "cross" and p["phase"] == "informed" and (r["ending"], r["criterion"]) == ("S1", "C7") else r for r in rs])
    run = Run(SETTINGS, "r", tmp_path)
    assert review.run_review(Gateway(run, 100, post=fail_in_chunk), RUBRIC, deepseek, inp, out, "x") == "ok"
    result = review.summarize(rows(run.reviews), "x", ["deepseek"], review.rubric_hash(RUBRIC))
    assert result["S1"]["provisional"] == "review" and "chunk problem" in result["S1"]["concerns"]


def test_deadline_timing_log_and_interrupted_spend(tmp_path):
    import threading
    release = threading.Event()

    def slow(url, key, body):
        release.wait(10)
        return mock.mock_post(url, key, body)

    settings = {**SETTINGS, "deadline_seconds": {"judge": 0.2, "generator": 0.2, "default": 0.2}}
    run = Run(settings, "r", tmp_path)
    body = review.judge_body(SETTINGS["judges"][0], RUBRIC, review.isolated_payloads(*family())[0])
    result = Gateway(run, 100, post=slow).chat(body)
    release.set()
    assert result["status"] == "timeout" and len(result["attempts"]) == 1 and result["cost_usd"] > 0
    log = rows(run.dir / "calls.jsonl")
    assert log[0]["outcome"] == "timeout" and log[0]["elapsed_s"] >= 0.2

    spent = Gateway(run, 100).spent
    with open(run.dir / "pending.jsonl", "a", encoding="utf-8") as f:       # 进程被杀：只有预留，没有结算
        f.write(json.dumps({"id": "killed", "cost_usd": 0.5}) + "\n")
    assert Gateway(run, 100).spent == pytest.approx(spent + 0.5)


def system_and_user(payload):
    body = review.judge_body(SETTINGS["judges"][0], RUBRIC, payload)
    return body["messages"][0]["content"], json.loads(body["messages"][1]["content"])


def test_split_review_prompts_match_their_inputs():
    inp, out = family()
    s0, s1, s2, cross = review.chunk_payloads(inp, out)
    full = review.informed_payload(inp, out)
    assert "task" not in full and "knower_cues" in full
    only = "Variants not included in this request are intentionally omitted"
    for payload, ending in ((s0, "S0"), (s1, "S1"), (s2, "S2")):
        system, user = system_and_user(payload)
        assert only in system and f"This ending is {ending}." in system
        assert "Pair checks" not in system and "cross-ending consistency review" not in system
        assert {v.split(".")[0] for v in user["stories"]} <= {ending, "probe"}
        assert {r["ending"] for r in user["required"]} == {ending}
        assert ('ending "probe"' in system) == any(v.startswith("probe") for v in user["stories"]) == (ending == "S2")
    assert "knower_cues" not in s0 and "person_B" not in s0

    system, user = system_and_user(cross)
    assert only in system and "expected to ask about different actions" in system
    for absent in ("Check both alignments", "Explicit versions", "Can each action follow directly", "Check in particular",
                   "C8:", "C10:"):
        assert absent not in system
    assert all(".conflicting.implicit" in v for v in user["stories"])
    assert {k["variant"] for k in user["questions_and_intended_answers"]} <= set(user["stories"])

    covered = {(r["criterion"], r["ending"]) for p in (s0, s1, s2) for r in p["required"]}
    assert covered == {(r["criterion"], r["ending"]) for r in full["required"]}
    text = " ".join(system_and_user(p)[0] for p in (s0, s1, s2, cross))
    for item in ("both alignments", "C7: preserve the precise scope", "test both assignments", "inspect lexical clues",
                 "awkward insertion", "cue length, topic, authority or recency", "Is B the same person",
                 "Setup, message and reply must stand on their own"):
        assert item in text


def test_full_isolated_and_cue_prompts_are_unaffected_by_split_blocks(tmp_path):
    inp, out = family()
    plain = tmp_path / "without_split_blocks.md"
    plain.write_text(re.sub(r"<!-- judge:(chunk\w*|cross) -->.*?<!-- /judge -->", "", RUBRIC.read_text(encoding="utf-8"),
                            flags=re.S), encoding="utf-8")
    judge = SETTINGS["judges"][0]
    for p in review.isolated_payloads(inp, out) + review.cue_payloads(inp, out) + [review.informed_payload(inp, out)]:
        assert review.judge_body(judge, plain, p) == review.judge_body(judge, RUBRIC, p)
    assert review.rubric_hash(plain) != review.rubric_hash(RUBRIC)


def test_seal_is_bound_to_judges_and_materials(tmp_path):
    run = Run(SETTINGS, "r", tmp_path)
    calibrate.calibrate(CFG, run, Gateway(run, 1000, post=mock.mock_post), CONFIRMED)
    assert calibrate.seal(run) == calibrate.sealed_rubric(run)
    other = Run({**SETTINGS, "judges": SETTINGS["judges"][:2] + SETTINGS["retired_judges"]}, "r", tmp_path)
    for action in (calibrate.seal, calibrate.sealed_rubric):
        with pytest.raises(StageError):
            action(other)
    meta = next(run.calibration.glob("*/meta.json"))
    saved = json.loads(meta.read_text(encoding="utf-8"))
    meta.write_text(json.dumps({**saved, "materials_hash": "old"}), encoding="utf-8")
    with pytest.raises(StageError):
        calibrate.seal(run)


def test_consecutive_failures_halt_only_that_judge(tmp_path):
    def post(url, key, body):
        status, resp = mock.mock_post(url, key, body)
        if body["model"].startswith("mistralai/"):
            resp["choices"][0]["message"]["content"] = "not json"
        return status, resp
    run = Run(SETTINGS, "r", tmp_path)
    path = calibrate.calibrate(CFG, run, Gateway(run, 1000, post=post), CONFIRMED)
    sent = [r for r in rows(run.ledger) if r["model"].startswith("mistralai/")]
    assert 3 <= len(sent) <= 3 + SETTINGS["workers"] * 2          # 并发中的请求可能多出几条
    table = pool.read_csv(path)
    assert {r["outcome"] for r in table if r["judge"] == "mistral"} == {"incomplete"}
    assert {r["status"] for r in table if r["judge"] != "mistral"} == {"ok"}


def test_cue_review_names_the_designated_cue_only():
    inp, out = family()
    for p in review.cue_payloads(inp, out):
        other = "source" if p["cue_type"] == "experience" else "experience"
        assert p["knower_cue_text"] == out[f"knower_cue_{p['cue_type']}"] and p["knower_cue_text"] in p["story"]
        assert out[f"knower_cue_{other}"] not in json.dumps(p, ensure_ascii=False)
        assert p["person_B"] == inp["knower_name"] and p["verified_fact"] == inp["claim_aligned"]
        system = review.judge_body(SETTINGS["judges"][0], RUBRIC, p)["messages"][0]["content"]
        assert "never means the source from which person A" in system and "Outside-cue:" in system
    assert all("knower_cue_text" not in str(r) for r in render.render_family(inp, out))


def test_seal_rejects_changed_request_content(tmp_path, monkeypatch):
    run = Run(SETTINGS, "r", tmp_path)
    calibrate.calibrate(CFG, run, Gateway(run, 1000, post=mock.mock_post), CONFIRMED)
    calibrate.seal(run)
    monkeypatch.setattr(review, "INSTRUCTION", review.INSTRUCTION + " ")      # 只改请求内容
    monkeypatch.setattr(review, "rubric_hash", lambda rubric: json.loads(
        next(run.calibration.glob("*/meta.json")).read_text(encoding="utf-8"))["rubric_hash"])
    for action in (calibrate.seal, calibrate.sealed_rubric):
        with pytest.raises(StageError):
            action(run)


def test_cue_negative_must_be_caught_on_the_changed_cue(tmp_path):
    case = next(c for c in calibrate.cases(CFG, CONFIRMED) if c["case"] == "N6")
    base = next(c for c in calibrate.cases(CFG, CONFIRMED) if c["case"] == "P_K30")
    assert [k for k in case["output"] if case["output"][k] != base["output"][k]] == ["knower_cue_source"]

    def flag(cue_type):
        return answering(lambda p, rs: [{**r, "rating": "1"} if r["criterion"] == "C3" and p["cue_type"] == cue_type
                                        else r for r in rs])
    for cue_type, expected in (("source", "detected"), ("experience", "missed")):
        run = Run(SETTINGS, cue_type, tmp_path)
        path = calibrate.calibrate(CFG, run, Gateway(run, 1000, post=flag(cue_type)), CONFIRMED)
        assert {r["outcome"] for r in pool.read_csv(path) if r["case"] == "N6"} == {expected}


def test_generator_uses_its_own_deadline(tmp_path):
    loaded = load_settings()
    run = Run(loaded, "r", tmp_path)
    assert Gateway(run, 100).deadline(CFG.model_id) == loaded["deadline_seconds"]["generator"]


def test_generator_timeout_is_billed_and_not_resent(tmp_path):
    from openai import APITimeoutError
    sent = []

    def create(**_):
        sent.append(1)
        raise APITimeoutError(request=None)

    client = SimpleNamespace(responses=SimpleNamespace(create=create))
    prices = {**SETTINGS["prices"], CFG.model_id: [2.0, 10.0]}
    run = Run({**SETTINGS, "prices": prices}, "r", tmp_path)
    result = Gateway(run, 100, openai_client=client).responses(build_request(CFG, SETTINGS["first_batch"][0]))
    assert result["status"] == "timeout" and len(sent) == 1
    assert result["cost_usd"] > 0.3 and Gateway(run, 100).spent == pytest.approx(result["cost_usd"])


def test_revision_is_appended_and_rendered_beside_the_first_version(tmp_path):
    run = Run(SETTINGS, "r", tmp_path)
    inp, out = family()
    fact = {"fact_id": "K28", "inputs": inp, "aliases": {"world": ["x"], "alternative": ["y"]}}
    append(run.locked, fact)
    append(run.generations, {"fact_id": "K28", "revision": 0, "output": out, "response": {}})
    stages.render_all(run)
    first = (run.readable / "K28.md").read_text(encoding="utf-8")
    changed = copy.deepcopy(out)
    changed["s0"]["action"] += " The hall office is open."
    append(run.generations, {"fact_id": "K28", "revision": 1, "output": changed, "response": {}})
    stages.render_all(run)
    assert (run.readable / "K28.md").read_text(encoding="utf-8") == first
    assert "The hall office is open." in (run.readable / "K28_rev1.md").read_text(encoding="utf-8")
    assert len(rows(run.generations)) == 2


def test_revise_checks_locked_inputs_and_failed_or_held_items_are_not_reviewed(tmp_path):
    run = Run(SETTINGS, "r", tmp_path)
    inp, out = build_request(CFG, SETTINGS["first_batch"][0]), family()[1]
    fid = SETTINGS["first_batch"][0]
    locked = {k: v for k, v in json.loads(inp["input"][-1]["content"]).items() if k != "generation_controls"}
    append(run.locked, {"fact_id": fid, "inputs": {**locked, "agent_name": "Changed"}, "aliases": {"world": [], "alternative": []}})
    append(run.generations, {"fact_id": fid, "revision": 0, "output": out, "response": {}})
    with pytest.raises(StageError, match="锁定"):
        stages.revise(CFG, run, None, fid, ["s1: fix."])
    append(run.generations, {"fact_id": fid, "revision": 1, "output": None, "response": {"status": "timeout"}})
    assert stages.unfinished_revisions(run) == {fid}
    assert stages.review_all(run, None, RUBRIC) == [f"{fid}: 最近一次修订未成功，跳过评审"]
    append(run.generations, {"fact_id": fid, "revision": 1, "output": out, "response": {}})
    assert stages.review_all(run, None, RUBRIC, hold=(fid,)) == [f"{fid}: 研究流程暂停，跳过评审"]


def test_export_review_finds_ratings_for_every_family_not_only_the_first(tmp_path):
    run = Run(SETTINGS, "r", tmp_path)
    for fid in ("K28", "K30"):
        inp, out = family(fid)
        append(run.locked, {"fact_id": fid, "inputs": inp, "aliases": {"world": ["x"], "alternative": ["y"]}})
        append(run.generations, {"fact_id": fid, "revision": 0, "output": out, "response": {}})
    stages.review_all(run, Gateway(run, 100, post=mock.mock_post), RUBRIC)
    assert stages.export_review(run) == 6
    assert [r["missing"] for r in pool.read_csv(run.queue)] == [""] * 6


def _locked_run(tmp_path):
    run = Run(SETTINGS, "r", tmp_path)
    for fid in ("K28", "K30"):
        inp, out = family(fid)
        append(run.locked, {"fact_id": fid, "inputs": inp, "aliases": {"world": ["x"], "alternative": ["y"]}})
        append(run.generations, {"fact_id": fid, "revision": 0, "output": out, "response": {}})
    return run


def test_review_runs_judges_in_parallel_with_one_request_each(tmp_path):
    run = _locked_run(tmp_path)
    lock, active, sent = threading.Lock(), {}, []
    peak = {"total": 0, "per_model": 0}

    def post(url, key, body):
        with lock:
            active[body["model"]] = active.get(body["model"], 0) + 1
            peak["total"] = max(peak["total"], sum(active.values()))
            peak["per_model"] = max(peak["per_model"], active[body["model"]])
            sent.append(digest({k: v for k, v in body.items() if k != "usage"}))
        time.sleep(0.005)
        with lock:
            active[body["model"]] -= 1
        return mock.mock_post(url, key, body)

    gateway = Gateway(run, 100, post=post)
    log = stages.review_all(run, gateway, RUBRIC)
    assert len(log) == 6 and all(line.endswith("ok") for line in log)
    assert peak == {"total": 3, "per_model": 1}
    assert len(sent) == len(set(sent)) == 60
    assert gateway.reserved == pytest.approx(0) and gateway.spent == pytest.approx(
        sum(r["cost_usd"] for r in rows(run.ledger)))
    assert len(rows(run.ledger)) == 60 and len(rows(run.reviews)) == 60

    stages.review_all(run, Gateway(run, 100, post=post), RUBRIC)      # 续跑不重发
    assert len(sent) == 60


def test_parallel_review_never_exceeds_the_budget(tmp_path):
    run = _locked_run(tmp_path)
    gateway = Gateway(run, 0.6, post=mock.mock_post)
    with pytest.raises(BudgetExceeded):
        stages.review_all(run, gateway, RUBRIC)
    assert gateway.spent <= 0.6 and gateway.reserved == pytest.approx(0)
