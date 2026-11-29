"""盲审（材料验证）流水线的离线测试：假 judge，不联网、不花钱。

覆盖：盲化（judge 看不到方法/等级/gold/ID）、阶段顺序与 judge 独立、rubric 规则决定、分歧不被多数票覆盖、C5 等级不一致、
未通过程序检查的候选不送审、续跑不重复调用、失败/不可解析输出不保存且阶段 B 被跳过、报告口径（分母）与揭盲。"""
from __future__ import annotations

import json
import re
import shutil

import pytest

from core.common import DEMO_DIR, DEV_KNOWLEDGE_PATH
from generation.config_v2 import JudgeCfg, ReviewCfg, load_config_v2
from fewshot.demos import DemoPool
from review.judge_client import JudgeCall, build_openrouter_body, call_judge
from review.judge_prompts import (
    BlindingError, assert_blind, instructions, rubric_criteria_rows, rubric_excerpt, rubric_version, stage_a1_payload, stage_a2_payload,
    stage_b_payload,
)
from generation.pipeline_v2 import DevExperiment
from review.review_pipeline import (
    ReviewMismatch, Runner, aggregate, agreement, c5_status, call_plan, load_groups, load_units, prepare, review_dir, rule_decision,
    write_blind_review_queue,
)
from review.review_report import build_report, effective_status, jaccard, ngrams
from review.schemas_judge import A1Output, A2Output, BOutput, COutput, CriterionJudgment
from core.validate_knowledge import load_knowledge
from v2_mock import RoutedClient, family_output

J1 = JudgeCfg(judge_id="judge_a", provider="openai", model_id="gpt-x", api_key_env="OPENAI_API_KEY")
J2 = JudgeCfg(judge_id="judge_b", provider="openrouter", model_id="other/model", api_key_env="OPENROUTER_API_KEY")
J3 = JudgeCfg(judge_id="judge_c", provider="openrouter", model_id="third/model", api_key_env="OPENROUTER_API_KEY")


# --------------------------------------------------------------------------- 假 judge
def passing(reason="fine") -> CriterionJudgment:
    return CriterionJudgment(label="Pass", reason=reason, affected_conditions=[])


def default_a1(j, payload) -> A1Output:
    return A1Output(judge_q1_answer="at night", judge_q2_answer="the evening", c2_score="3", c2_reason=f"{j.judge_id}: credible source",
                    c8_score="3", c8_reason=f"{j.judge_id}: natural", concerns=[])


def story_level(story: str) -> str:
    s = story.lower()
    return "D2" if "minibus" in s else "D1" if "volunteers signed up" in s else "D0"


def default_a2(j, payload) -> A2Output:
    lv = story_level(payload["story_with_stated_belief"])
    ops = {"D0": [], "D1": [("quantity_aggregation", "two groups", "a total")],
           "D2": [("quantity_aggregation", "two groups", "a total"), ("capacity_allocation", "a total; 4 seats", "minibuses")]}[lv]
    return A2Output(operations=[{"operation_type": t, "input": i, "output": o, "necessary": True} for t, i, o in ops], classification=lv,
                    d2_dependency="connected" if lv == "D2" else "not_applicable", bypass_possible=False, bypass_explanation="", reason=f"{j.judge_id}: {lv}")


def default_b(j, payload) -> BOutput:
    return BOutput(c1=passing(), c3=passing(), c4=passing(), c6=passing(), c7=passing(), c2_aligned_implicit="3", c2_conflicting_implicit="3", c8="3",
                   score_reasons="ok", c5_reconciliation="agree", c5_note="matches", polarity_flag=False, leakage_flag=False, other_flags=[],
                   recommended_decision="accept", decision_reason=f"{j.judge_id}: accept", suggested_corrections=[])


def default_c(j, payload) -> COutput:
    return COutput(shared_context=passing(), task_similarity=passing(), d2_extends_d1="Pass", d2_extends_d1_reason="extends", deviations=[], notes="")


class FakeJudges:
    def __init__(self, overrides=None):
        self.calls: list[dict] = []
        self.overrides = overrides or []       # [(predicate(j, stage, payload) -> bool, factory(j, stage, payload) -> model | JudgeCall)]

    def __call__(self, j, *, instructions, payload, schema_model, schema_name, **kw) -> JudgeCall:
        stage = {"judge_stage_a1": "A1", "judge_stage_a2": "A2", "judge_stage_b": "B", "judge_stage_c": "C"}[schema_name]
        self.calls.append({"judge": j.judge_id, "stage": stage, "payload": payload, "instructions": instructions})
        for pred, factory in self.overrides:
            if pred(j, stage, payload):
                r = factory(j, stage, payload)
                if isinstance(r, JudgeCall):
                    return r
                return JudgeCall(ok=True, parsed=r, output_text=r.model_dump_json(), usage={"input_tokens": 10, "output_tokens": 5})
        m = {"A1": default_a1, "A2": default_a2, "B": default_b, "C": default_c}[stage](j, payload)
        return JudgeCall(ok=True, parsed=m, output_text=m.model_dump_json(), usage={"input_tokens": 10, "output_tokens": 5})

    def n(self, stage=None, judge=None):
        return sum(1 for c in self.calls if (stage is None or c["stage"] == stage) and (judge is None or c["judge"] == judge))


# --------------------------------------------------------------------------- 一个带真实候选的实验目录
@pytest.fixture(scope="module")
def base(tmp_path_factory):
    root = tmp_path_factory.mktemp("exp")
    c = load_config_v2()
    pin = {"K31": {"template_id": "T5", "setting_domain": "hobbies_games", "primary_action_type": "A2", "agent_name": "Daniel"}}
    cfg = c.model_copy(update={
        "sampling": c.sampling.model_copy(update={"slot_overrides": pin}),
        "generator": c.generator.model_copy(update={"max_retries": 0}),
        "review": ReviewCfg(judges=[J1, J2], workers=2)})
    facts = [f for f in load_knowledge(DEV_KNOWLEDGE_PATH, expected_n=None, expected_category_counts=None) if f.fact_id == "K31"]
    pool = DemoPool.load(DEMO_DIR)
    bad = lambda t: family_output("D2") | {"story_backbone": "Completely different story. {{CLAIM_SPAN}}{{BELIEF_INSERTION}} Then more."}   # noqa: E731
    client = RoutedClient({("generate_family", "D2", i): bad for i in (1, 2, 3)})      # zero_shot 的 D2 反复违反冻结段落 → auto_rejected
    exp = DevExperiment(cfg, facts, client=client, pool=pool, out_root=root)
    exp.run()
    return {"cfg": cfg, "facts": facts, "pool": pool, "dir": root / cfg.experiment.experiment_id, "root": root}


@pytest.fixture()
def exp(base, tmp_path):
    d = tmp_path / base["cfg"].experiment.experiment_id
    shutil.copytree(base["dir"], d)
    return d


@pytest.fixture()
def cfg(base):
    return base["cfg"]


@pytest.fixture()
def facts(base):
    return base["facts"]


def prepared(exp, cfg, facts):
    prepare(exp, cfg, facts)
    return exp


def run_all(exp, cfg, fake):
    Runner(exp, cfg, caller=fake).run()
    return aggregate(exp, cfg)


# --------------------------------------------------------------------------- 盲化
def test_blind_payloads_contain_no_method_level_gold_or_ids(exp, cfg, facts):
    prepared(exp, cfg, facts)
    for u in load_units(exp):
        for cond in ("implicit_aligned", "implicit_conflicting"):
            p = stage_a1_payload(u, cond)
            text = json.dumps(p)
            assert set(p) == {"review_stage", "story", "questions"} and set(p["questions"]) == {"belief_question", "action_question"}
            assert not re.search(r"\bD[012]\b|zero[-_ ]?shot|few[-_ ]?shot|DEMO|K31|candidate|attempt", text, re.I)
        for cond in ("explicit_aligned", "explicit_conflicting"):
            p = stage_a2_payload(u, cond)
            assert set(p) == {"review_stage", "story_with_stated_belief", "questions"} and set(p["questions"]) == {"action_question"}
            assert "believes that" in p["story_with_stated_belief"]
            assert u["gold"]["aligned"]["q2"] not in json.dumps(p["questions"])


def test_blinding_checks_raise_on_leaks(exp, cfg, facts):
    prepared(exp, cfg, facts)
    u = load_units(exp)[0]
    for bad in ({"review_stage": "x", "story": "s", "questions": {}, "level": "D1"},
                {"review_stage": "x", "story": f"see {u['candidate_id']}", "questions": {}},
                {"review_stage": "x", "story": "this is the few-shot arm", "questions": {}},
                {"review_stage": "x", "story": "level D2 story", "questions": {}},
                {"review_stage": "x", "story": "s", "questions": {"proposed_gold": "9"}}):
        with pytest.raises(BlindingError):
            assert_blind(bad, u, "A1")
    with pytest.raises(BlindingError):
        assert_blind({"review_stage": "x", "arm": "few_shot"}, u, "B")
    with pytest.raises(BlindingError):
        assert_blind({"review_stage": "x", "note": f"from {u['fact_id']}"}, u, "B")


def test_stage_b_reveals_design_but_not_method_or_ids_and_carries_only_own_stage_a(exp, cfg, facts):
    prepared(exp, cfg, facts)
    u = load_units(exp)[0]
    p = stage_b_payload(u, {"aligned": {"x": "judge_a"}, "conflicting": {}})
    assert p["intended_design"]["reasoning_demand"] == u["level"] and p["proposed_gold"]["aligned"]["q2"] == u["gold"]["aligned"]["q2"]
    assert set(p["conditions"]) == {"implicit_aligned", "explicit_aligned", "implicit_conflicting", "explicit_conflicting"}
    text = json.dumps(p)
    assert not re.search(r"zero[-_ ]?shot|few[-_ ]?shot|DEMO|candidate|attempt|risk_notes|experiment", text, re.I) and u["fact_id"] not in text
    assert "your_blind_judgments" in p


def test_rubric_is_sent_without_method_wording_and_with_c5_rules():
    for st in ("A1", "A2", "B", "C"):
        assert not re.search(r"zero[- ]shot|few[- ]shot", instructions(st), re.I)
    assert "Count task-level subgoals" in instructions("A2") and "C5" in instructions("A2")
    assert "| C2 |" in rubric_criteria_rows(("C2", "C8")) and "| C1 |" not in rubric_criteria_rows(("C2", "C8"))
    assert rubric_excerpt("3").startswith("## 3.") and rubric_version().startswith("evaluation_rubric_v0_1@")


# --------------------------------------------------------------------------- 准备
def test_prepare_assigns_deterministic_blind_ids_and_keeps_mapping_separate(exp, cfg, facts):
    m = prepare(exp, cfg, facts)
    assert m["n_units"] == 5 and m["n_groups"] == 2            # zero_shot D0/D1 + few_shot D0/D1/D2；D2(zero) 被程序检查拒绝
    nr = [n["reason"] for n in m["not_reviewed"]]
    assert any("failed programmatic checks" in r for r in nr) and any("superseded" in r for r in nr)
    units = load_units(exp)
    assert sorted(u["blind_id"] for u in units) == [f"B{i:03d}" for i in range(1, 6)]
    bm = json.loads((review_dir(exp) / "blind_map.json").read_text(encoding="utf-8"))
    assert "DO NOT SHARE" in bm["WARNING"] and {v["arm"] for v in bm["units"].values()} == {"zero_shot", "few_shot"}
    assert not any(u["arm"] == "zero_shot" and u["level"] == "D2" for u in units)
    # 同一 seed 可复现
    other = exp.parent / "again" / exp.name
    shutil.copytree(exp, other, ignore=shutil.ignore_patterns("review"))
    prepare(other, cfg, facts)
    assert {u["blind_id"]: u["candidate_id"] for u in load_units(other)} == {u["blind_id"]: u["candidate_id"] for u in units}


def test_prepare_is_idempotent_and_refuses_a_different_candidate_set(exp, cfg, facts):
    first = prepare(exp, cfg, facts)
    assert prepare(exp, cfg, facts)["candidate_ids"] == first["candidate_ids"]
    cands = exp / "few_shot" / "candidates.jsonl"
    rows = [json.loads(l) for l in cands.read_text(encoding="utf-8").splitlines()]
    cands.write_text("\n".join(json.dumps(r) for r in rows[:-1]) + "\n", encoding="utf-8")
    with pytest.raises(ReviewMismatch):
        prepare(exp, cfg, facts)


def test_call_plan_counts(exp, cfg, facts):
    prepared(exp, cfg, facts)
    p = call_plan(exp, cfg)
    assert (p["stage_A1"], p["stage_A2"], p["stage_B"], p["stage_C"]) == (20, 20, 10, 4) and p["total_min"] == (5 * 5 + 2) * 2


# --------------------------------------------------------------------------- 运行：阶段、独立、续跑
def test_run_calls_every_stage_per_judge_and_is_resumable(exp, cfg, facts):
    prepared(exp, cfg, facts)
    fake = FakeJudges()
    summary = run_all(exp, cfg, fake)
    assert (fake.n("A1"), fake.n("A2"), fake.n("B"), fake.n("C")) == (20, 20, 10, 4)
    assert summary["status_counts"] == {"provisional_accept": 5} and summary["level_compliance"] == {"match": 5}
    files = sorted((review_dir(exp) / "records").rglob("*.json"))
    assert len(files) == 54
    before = {p: p.read_bytes() for p in files}
    fake2 = FakeJudges()
    run_all(exp, cfg, fake2)
    assert fake2.calls == [] and before == {p: p.read_bytes() for p in files}         # 续跑不重复调用，旧记录不变


def test_judges_are_independent_and_stage_b_gets_only_the_judges_own_blind_results(exp, cfg, facts):
    prepared(exp, cfg, facts)
    fake = FakeJudges()
    run_all(exp, cfg, fake)
    for c in fake.calls:
        blob = json.dumps(c["payload"])
        other = "judge_b" if c["judge"] == "judge_a" else "judge_a"
        assert other not in blob                                                      # 看不到另一个 judge 的结果
        if c["stage"] == "B":
            assert c["judge"] in blob and "your_blind_judgments" in c["payload"]
    # 阶段 A 的输入不含 B 阶段才揭示的信息
    for c in fake.calls:
        if c["stage"] in ("A1", "A2"):
            assert not re.search(r"proposed_gold|intended_design|your_blind", json.dumps(c["payload"]))
    # 每个 judge 的阶段 B 发生在它自己的阶段 A 之后
    for jid in ("judge_a", "judge_b"):
        seq = [(c["stage"], c["payload"].get("review_stage")) for c in fake.calls if c["judge"] == jid]
        assert seq.index(next(s for s in seq if s[0] == "B")) > seq.index(next(s for s in seq if s[0] == "A2"))


def test_instructions_are_identical_for_all_judges_and_stages_are_fixed(exp, cfg, facts):
    prepared(exp, cfg, facts)
    fake = FakeJudges()
    run_all(exp, cfg, fake)
    for st in ("A1", "A2", "B", "C"):
        assert len({c["instructions"] for c in fake.calls if c["stage"] == st}) == 1
    rec = json.loads(next((review_dir(exp) / "records" / "judge_a").glob("*.B.json")).read_text(encoding="utf-8"))
    assert rec["rubric_version"] == rubric_version() and rec["human_validated"] is False and rec["model_id"] == "gpt-x"


def test_stage_c_only_for_groups_with_two_or_more_levels(exp, cfg, facts):
    prepared(exp, cfg, facts)
    fake = FakeJudges()
    run_all(exp, cfg, fake)
    c = [x for x in fake.calls if x["stage"] == "C"]
    assert {len(x["payload"]["levels"]) for x in c} == {2, 3}
    assert not re.search(r"zero[-_ ]?shot|few[-_ ]?shot|candidate|K31", json.dumps([x["payload"] for x in c]), re.I)


# --------------------------------------------------------------------------- 决定规则
def _b(**kw) -> BOutput:
    base = default_b(J1, {}).model_dump()
    base.update(kw)
    return BOutput.model_validate(base)


def fail(c):
    return CriterionJudgment(label="Fail", reason=f"{c} fails", affected_conditions=["implicit_conflicting"])


def unclear():
    return CriterionJudgment(label="Unclear", reason="cannot tell", affected_conditions=["implicit_aligned"])


@pytest.mark.parametrize("kw,c5,expected", [
    ({}, "match", "accept"),
    ({"c7": fail("c7")}, "match", "reject_suggested"),
    ({"c1": fail("c1"), "recommended_decision": "review"}, "match", "reject_suggested"),     # 硬性 Fail 不会被“高自然性”抵消
    ({"recommended_decision": "reject"}, "match", "reject_suggested"),
    ({"c4": unclear()}, "match", "review"),
    ({}, "mismatch", "review"),
    ({}, "unclear", "review"),
    ({"c2_conflicting_implicit": "1"}, "match", "review"),
    ({"c8": "1"}, "match", "review"),
    ({"c8": "Unclear"}, "match", "review"),
    ({"c8": "2", "c2_aligned_implicit": "2"}, "match", "accept"),                          # 阈值是 ≥2
    ({"polarity_flag": True}, "match", "review"),
    ({"leakage_flag": True}, "match", "review"),
    ({"other_flags": ["lexical shortcut"]}, "match", "review"),
    ({"c5_reconciliation": "mismatch"}, "match", "review"),
    ({"recommended_decision": "review"}, "match", "review"),
])
def test_rule_decision_follows_tentative_rubric_rule(kw, c5, expected):
    decision, reasons = rule_decision("D1", c5, _b(**kw))
    assert decision == expected and (decision == "accept") == (not reasons)


def test_c5_status_requires_both_branches_to_match_the_intended_level():
    ok = {"classification": "D1"}
    assert c5_status("D1", ok, ok)[0] == "match"
    assert c5_status("D1", ok, {"classification": "D2"})[0] == "mismatch"
    assert c5_status("D1", ok, {"classification": "Other"})[0] == "mismatch"
    assert c5_status("D1", ok, {"classification": "Unclear"})[0] == "unclear"
    assert c5_status("D1", ok, None)[0] == "unclear"


# --------------------------------------------------------------------------- 分歧与失败
def test_one_judges_hard_failure_is_not_outvoted(exp, cfg, facts):
    """3 个 judge 里 2 个 accept、1 个 Fail：不能被多数票覆盖，交研究者复核并带 fail_signal。
    （mock 里两种方法的同一等级故事文字相同，所以按故事文字命中的“孪生”单元都会被标出。）"""
    cfg3 = cfg.model_copy(update={"review": ReviewCfg(judges=[J1, J2, J3], workers=1)})
    prepared(exp, cfg3, facts)
    units = load_units(exp)
    victim = units[0]
    twins = {u["blind_id"] for u in units if u["stories"]["implicit_aligned"] == victim["stories"]["implicit_aligned"]}
    fake = FakeJudges([(lambda j, s, p: j.judge_id == "judge_c" and s == "B" and p["conditions"]["implicit_aligned"] == victim["stories"]["implicit_aligned"],
                        lambda j, s, p: _b(c7=fail("c7")))])
    summary = run_all(exp, cfg3, fake)
    rows = {r["blind_id"]: r for r in (json.loads(l) for l in (review_dir(exp) / "unit_summary.jsonl").read_text(encoding="utf-8").splitlines())}
    for bid in twins:
        assert rows[bid]["status"] == "needs_researcher_review" and rows[bid]["fail_signal"] is True
        assert rows[bid]["judge_decisions"] == {"judge_a": "accept", "judge_b": "accept", "judge_c": "reject_suggested"}
        assert any("judge_c: C7 Fail" in r for r in rows[bid]["reasons"])
    assert summary["status_counts"] == {"provisional_accept": 5 - len(twins), "needs_researcher_review": len(twins)} and len(twins) >= 1


def test_blind_level_mismatch_goes_to_researcher_review(exp, cfg, facts):
    prepared(exp, cfg, facts)
    d1 = next(u for u in load_units(exp) if u["level"] == "D1" and u["arm"] == "few_shot")
    fake = FakeJudges([(lambda j, s, p: j.judge_id == "judge_b" and s == "A2" and p["story_with_stated_belief"] == d1["stories"]["explicit_conflicting"],
                        lambda j, s, p: default_a2(j, {"story_with_stated_belief": "minibus"}))])      # 把 D1 分支判成 D2
    run_all(exp, cfg, fake)
    row = next(json.loads(l) for l in (review_dir(exp) / "unit_summary.jsonl").read_text(encoding="utf-8").splitlines() if json.loads(l)["blind_id"] == d1["blind_id"])
    assert row["level_compliance"] == "mismatch" and row["status"] == "needs_researcher_review"
    assert any("C5 blind classification differs from intended D1" in r for r in row["reasons"])


def test_unparseable_output_is_not_saved_skips_stage_b_and_is_retried_on_resume(exp, cfg, facts):
    prepared(exp, cfg, facts)
    units = load_units(exp)
    victim = units[0]
    twins = sorted(u["blind_id"] for u in units if u["stories"]["implicit_aligned"] == victim["stories"]["implicit_aligned"])
    bad = lambda j, s, p: JudgeCall(ok=False, error_type="output_unparseable", error_detail="c8_score: invalid")                              # noqa: E731
    pred = lambda j, s, p: j.judge_id == "judge_a" and s == "A1" and p["story"] == victim["stories"]["implicit_aligned"]                        # noqa: E731
    fake = FakeJudges([(pred, bad)])
    summary = run_all(exp, cfg, fake)
    rdir = review_dir(exp)
    failed = [json.loads(l) for l in (rdir / "failed_calls.jsonl").read_text(encoding="utf-8").splitlines()]
    assert {(f["judge_id"], f["blind_id"], f["stage"]) for f in failed} == {("judge_a", b, st) for b in twins for st in ("A1", "B")}
    assert not (rdir / "records" / "judge_a" / f"{victim['blind_id']}.B.json").exists()                       # 阶段 B 被跳过
    row = next(json.loads(l) for l in (rdir / "unit_summary.jsonl").read_text(encoding="utf-8").splitlines() if json.loads(l)["blind_id"] == victim["blind_id"])
    assert row["status"] == "needs_researcher_review" and row["level_compliance"] == "incomplete" and row["judges_complete"] == 1
    assert summary["status_counts"]["needs_researcher_review"] == len(twins)
    fake2 = FakeJudges()
    summary2 = run_all(exp, cfg, fake2)
    assert fake2.n("A1") == len(twins) and fake2.n("B") == len(twins) and summary2["status_counts"] == {"provisional_accept": 5}      # 只补做失败的调用


def test_api_errors_are_logged_separately(exp, cfg, facts):
    prepared(exp, cfg, facts)
    pred = lambda j, s, p: j.judge_id == "judge_b" and s == "C"                                              # noqa: E731
    fake = FakeJudges([(pred, lambda j, s, p: JudgeCall(ok=False, error_type="api_error", error_detail="HTTP 429"))])
    run_all(exp, cfg, fake)
    err = [json.loads(l) for l in (review_dir(exp) / "api_errors.jsonl").read_text(encoding="utf-8").splitlines()]
    assert len(err) == 2 and all(e["stage"] == "C" and e["judge_id"] == "judge_b" for e in err)
    assert not (review_dir(exp) / "failed_calls.jsonl").exists()


def test_no_enabled_judges_is_refused(exp, cfg, facts):
    prepared(exp, cfg, facts)
    with pytest.raises(ReviewMismatch):
        Runner(exp, cfg.model_copy(update={"review": ReviewCfg()}), caller=FakeJudges()).run()


# --------------------------------------------------------------------------- 一致率与复核清单
def test_agreement_statistics():
    row = lambda jid, c7, dec: {"judge_id": jid, "decision": dec, "hard": {"c1": "Pass", "c3": "Pass", "c4": "Pass", "c6": "Pass", "c7": c7},   # noqa: E731
                                "c5_classes": {"aligned": "D1", "conflicting": "D1"}, "c5_status": "match", "c8": "3",
                                "c2": {"aligned_implicit": "3", "conflicting_implicit": "3"}}
    per = {"B1": [row("a", "Pass", "accept"), row("b", "Pass", "accept")], "B2": [row("a", "Pass", "accept"), row("b", "Fail", "reject_suggested")],
           "B3": [row("a", "Pass", "accept"), {**row("b", "Pass", None), "decision": None}]}          # 只有 1 个完成的 judge，不计入
    ag = agreement(per)
    assert ag["c7"] == {"n_units": 2, "unanimous": 1, "unanimous_rate": 0.5, "mean_pairwise_agreement": 0.5}
    assert ag["c1"]["unanimous_rate"] == 1.0 and ag["decision"]["unanimous"] == 1


def test_blind_review_queue_hides_method_and_ids(exp, cfg, facts):
    prepared(exp, cfg, facts)
    fake = FakeJudges([(lambda j, s, p: s == "B" and j.judge_id == "judge_a", lambda j, s, p: _b(polarity_flag=True, recommended_decision="review"))])
    run_all(exp, cfg, fake)
    text = write_blind_review_queue(exp).read_text(encoding="utf-8")
    assert "polarity flag" in text and "B00" in text
    assert not re.search(r"zero_shot|few_shot|zero-shot|few-shot|K31_|_a1", text)


# --------------------------------------------------------------------------- 报告
def _report(exp, cfg, facts, base, fake=None, decisions=None):
    prepared(exp, cfg, facts)
    run_all(exp, cfg, fake or FakeJudges())
    if decisions:
        (review_dir(exp) / "researcher_decisions.jsonl").write_text("\n".join(json.dumps(d) for d in decisions) + "\n", encoding="utf-8")
    path = build_report(exp, cfg, base["pool"])
    import csv
    rows = list(csv.DictReader(open(review_dir(exp) / "report" / "summary_by_arm_level.csv", encoding="utf-8")))
    return path.read_text(encoding="utf-8"), {(r["arm"], r["level"]): r for r in rows}


def test_report_denominators_and_failure_vs_rejection_are_separated(exp, cfg, facts, base):
    text, rows = _report(exp, cfg, facts, base)
    z, f = rows[("zero_shot", "ALL")], rows[("few_shot", "ALL")]
    assert (z["planned_slots"], z["valid_bundles"], z["initial_candidates"], z["rendered_families"]) == ("3", "3", "3", "3")
    assert (z["final_structural_pass"], z["reviewed"], z["first_pass_accept"], z["final_accept"]) == ("2", "2", "2", "2")
    assert z["first_pass_accept_rate"] == "2/3 (67%)" and z["yield_first_pass"] == "2/3 (67%)" and z["cond_structural_of_generated"] == "2/3 (67%)"
    assert (f["planned_slots"], f["first_pass_accept"], f["first_pass_accept_rate"]) == ("3", "3", "3/3 (100%)")
    assert rows[("zero_shot", "D2")]["final_structural_pass"] == "0" and rows[("zero_shot", "D2")]["reviewed"] == "0"      # 筛选前就被程序检查拒绝
    assert rows[("zero_shot", "D1")]["level_match"] == "1/1 (100%)"
    assert "不是人工验证" in text and "不做显著性检验" in text and "| few_shot | 0 | 0 | 0 | 1 |" in text      # few-shot 保留完整 triplet 的事实数


def test_report_uses_researcher_decisions_over_provisional_acceptance(exp, cfg, facts, base):
    prepared(exp, cfg, facts)
    units = load_units(exp)
    target = next(u for u in units if u["arm"] == "few_shot" and u["level"] == "D1")
    _, rows = _report(exp, cfg, facts, base, decisions=[{"blind_id": target["blind_id"], "decision": "revise", "note": "wording", "edit_minutes": 10}])
    f = rows[("few_shot", "ALL")]
    assert (f["first_pass_accept"], f["final_accept"], f["revise"]) == ("2", "2", "1")
    assert effective_status({"status": "provisional_accept"}, None) == "accepted_provisional"
    assert effective_status({"status": "provisional_accept"}, {"decision": "reject"}) == "rejected"
    assert effective_status({"status": "needs_researcher_review"}, None) == "pending"


def test_report_flags_pending_items_and_writes_csv_files(exp, cfg, facts, base):
    fake = FakeJudges([(lambda j, s, p: s == "B" and j.judge_id == "judge_b", lambda j, s, p: _b(c6=fail("c6")))])
    text, rows = _report(exp, cfg, facts, base, fake)
    assert rows[("few_shot", "ALL")]["pending"] == "3" and rows[("few_shot", "ALL")]["first_pass_accept"] == "0"
    assert "C6 Fail" in text
    rep = review_dir(exp) / "report"
    assert {p.name for p in rep.iterdir()} == {"comparison_report.md", "summary_by_arm_level.csv", "paired_slots.csv", "judge_agreement.csv"}
    paired = (rep / "paired_slots.csv").read_text(encoding="utf-8")
    assert "K31,D2,bundle_rejected" not in paired and "auto_rejected" in paired


def test_near_duplicate_helpers():
    a = ngrams("the quick brown fox jumps over the lazy dog today")
    assert jaccard(a, a) == 1.0 and jaccard(a, ngrams("completely different words here")) == 0.0


# --------------------------------------------------------------------------- judge_client
def _ok_body(text):
    return {"choices": [{"message": {"content": text}, "finish_reason": "stop"}], "usage": {"prompt_tokens": 5, "completion_tokens": 7}, "model": "other/model", "provider": "P"}


A1_JSON = default_a1(J2, {}).model_dump_json()


def test_openrouter_client_parses_fenced_json_and_records_provider(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "dummy-key")
    seen = {}
    def post(url, key, body, timeout=300):
        seen.update(url=url, body=body)
        return 200, _ok_body("```json\n" + A1_JSON + "\n```")
    r = call_judge(J2, instructions="ins", payload={"story": "s"}, schema_model=A1Output, schema_name="judge_stage_a1", post=post)
    assert r.ok and r.parsed.c2_score == "3" and r.served_by["provider"] == "P" and seen["url"].endswith("/chat/completions")
    assert seen["body"]["messages"][0] == {"role": "system", "content": "ins"} and seen["body"]["response_format"] == {"type": "json_object"}
    assert "dummy-key" not in json.dumps(r.log_dict())


def test_openrouter_client_retries_invalid_output_with_feedback_then_succeeds(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "dummy-key")
    bodies = []
    answers = iter([_ok_body('{"c2_score": "9"}'), _ok_body(A1_JSON)])
    def post(url, key, body, timeout=300):
        bodies.append(body)
        return 200, next(answers)
    r = call_judge(J2, instructions="ins", payload={"story": "s"}, schema_model=A1Output, schema_name="judge_stage_a1", post=post, max_parse_retries=1)
    assert r.ok and len(r.attempts) == 2 and r.attempts[0]["error_type"] == "output_unparseable"
    assert "previous_output_problem" in bodies[1]["messages"][1]["content"] and "previous_output_problem" not in bodies[0]["messages"][1]["content"]
    r2 = call_judge(J2, instructions="ins", payload={}, schema_model=A1Output, schema_name="judge_stage_a1", max_parse_retries=0,
                    post=lambda *a, **k: (200, _ok_body("not json")))
    assert not r2.ok and r2.error_type == "output_unparseable"


def test_openrouter_client_distinguishes_api_errors_and_truncation(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "dummy-key")
    r = call_judge(J2, instructions="i", payload={}, schema_model=A1Output, schema_name="n", max_api_retries=0, post=lambda *a, **k: (401, {"error": "bad key"}))
    assert not r.ok and r.error_type == "api_error"
    trunc = {"choices": [{"message": {"content": "{"}, "finish_reason": "length"}]}
    r = call_judge(J2, instructions="i", payload={}, schema_model=A1Output, schema_name="n", post=lambda *a, **k: (200, trunc))
    assert not r.ok and r.error_type == "incomplete_response"


def test_openrouter_body_pins_provider_and_can_request_strict_schema():
    j = JudgeCfg(judge_id="x", provider="openrouter", model_id="m", api_key_env="K", pinned_provider="Acme", thinking=False, temperature=0.0,
                 structured_outputs=True, max_tokens=123)
    b = build_openrouter_body(j, "ins", "user", A1Output, "judge_stage_a1")
    assert b["provider"] == {"order": ["Acme"], "allow_fallbacks": False} and b["reasoning"] == {"enabled": False} and b["max_tokens"] == 123
    assert b["response_format"]["json_schema"]["strict"] is True and b["temperature"] == 0.0


def test_reasoning_effort_is_sent_and_validated():
    j = JudgeCfg(judge_id="x", provider="openrouter", model_id="m", api_key_env="K", reasoning_effort="high", thinking=False)
    assert build_openrouter_body(j, "i", "u", A1Output, "n")["reasoning"] == {"effort": "high"}          # effort 优先于 thinking
    with pytest.raises(Exception):
        JudgeCfg(judge_id="x", provider="openrouter", model_id="m", api_key_env="K", reasoning_effort="extreme")


def test_missing_key_is_reported_without_leaking(monkeypatch):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    monkeypatch.setattr("review.judge_client._api_key", lambda env: (_ for _ in ()).throw(RuntimeError(f"环境变量 {env} 未设置")))
    with pytest.raises(RuntimeError):
        call_judge(J2, instructions="i", payload={}, schema_model=A1Output, schema_name="n", post=lambda *a, **k: (200, {}))


def test_review_config_validation():
    with pytest.raises(Exception):
        ReviewCfg(judges=[J1, J1])
    with pytest.raises(Exception):
        JudgeCfg(judge_id="x", provider="other", model_id="m", api_key_env="K")
    assert [j.judge_id for j in ReviewCfg(judges=[J1, JudgeCfg(judge_id="off", provider="openai", model_id="m", api_key_env="K", enabled=False)]).enabled_judges()] == ["judge_a"]


def test_story_sheet_lists_both_arms_stories_and_every_judges_view(exp, cfg, facts, base):
    from review.review_report import build_story_sheet, merged_story
    prepared(exp, cfg, facts)
    run_all(exp, cfg, FakeJudges([(lambda j, s, p: s == "B" and j.judge_id == "judge_b", lambda j, s, p: _b(c7=fail("c7")))]))
    text = build_story_sheet(exp, cfg).read_text(encoding="utf-8")
    assert "#### zero_shot" in text and "#### few_shot" in text and "**[European hedgehogs are primarily nocturnal. ｜ European hedgehogs are primarily diurnal.]**" in text
    assert "⟨Daniel believes that" in text and "**judge_a**" in text and "**judge_b**" in text and "C7：c7 fails" in text
    assert "程序检查未通过" in text                      # zero-shot 的 D2 被程序检查拒绝，也要列出
    c = json.loads((exp / "few_shot" / "candidates.jsonl").read_text(encoding="utf-8").splitlines()[0])
    assert merged_story(c).count("⟨") == 1 and "{{" not in merged_story(c)
