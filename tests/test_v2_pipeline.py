"""三阶段流水线的离线端到端测试：假客户端按 mode 路由，不联网、不花钱。

覆盖：共享上下文只生成一次且两种方法共用；zero-shot 无示范、few-shot 仅在阶段 1/2 带示范；指令在两种方法间完全相同；
冻结段落被改写时拒绝并带反馈重新生成；缺级/失败状态；纯 API 错误不保存且可续跑；续跑不重复调用；manifest 变化被拒绝；
重跑不覆盖旧结果；未批准示范拒绝注入。"""
from __future__ import annotations

import json

import openai
import pytest

from core.common import DEMO_DIR, DEV_KNOWLEDGE_PATH
from generation.config_v2 import load_config_v2
from fewshot.demos import DemoNotApproved, DemoPool, select_demos
from fakes import REQ
from generation.pipeline_v2 import DevExperiment, ExperimentMismatch, assign_group_slots
from generation.prompts_v2 import MODES, build_instructions, load_prompt_v2
from core.validate_knowledge import load_knowledge
from v2_mock import SHARED, RoutedClient, deep, family_output, propose_output


@pytest.fixture(scope="module")
def all_facts():
    return load_knowledge(DEV_KNOWLEDGE_PATH, expected_n=None, expected_category_counts=None)


@pytest.fixture()
def cfg():
    c = load_config_v2()
    pin = {"K31": {"template_id": "T5", "setting_domain": "hobbies_games", "primary_action_type": "A2", "agent_name": "Daniel"}}
    return c.model_copy(update={
        "sampling": c.sampling.model_copy(update={"slot_overrides": pin}),
        "generator": c.generator.model_copy(update={"max_retries": 0}),       # 假的 API 错误不重试、不 sleep
    })


@pytest.fixture()
def k31(all_facts):
    return [f for f in all_facts if f.fact_id == "K31"]


@pytest.fixture()
def pool():
    return DemoPool.load(DEMO_DIR)          # 导出的 projection 文件：真正发给模型的示范


def make(cfg, facts, client, pool, tmp_path):
    return DevExperiment(cfg, facts, client=client, pool=pool, out_root=tmp_path)


def status_map(summary):
    return {(r["arm"], r["level"]): r["status"] for r in summary["slots"]}


def n_msgs(call):
    return len(call["kw"]["input"])


# --------------------------------------------------------------------------- 主流程
def test_end_to_end_both_arms(cfg, k31, pool, tmp_path):
    client = RoutedClient()
    exp = make(cfg, k31, client, pool, tmp_path)
    summary = exp.run()
    assert set(status_map(summary).values()) == {"needs_human_review"} and len(status_map(summary)) == 6
    # 共享上下文只生成一次（不是每种方法各一次），且发生在所有 propose 之前
    assert client.n("generate_shared_context") == 1 and client.n("propose_bundles") == 2 and client.n("generate_family") == 6
    assert client.calls[0]["mode"] == "generate_shared_context" and n_msgs(client.calls[0]) == 1
    # zero-shot 没有任何示范；few-shot 只在阶段 1/2 带示范
    sizes = {(c["mode"], c["level"]): sorted(n_msgs(x) for x in client.calls if (x["mode"], x["level"]) == (c["mode"], c["level"])) for c in client.calls}
    assert sizes[("propose_bundles", None)] == [1, 7]                   # 1 条真实任务；few-shot：3 组示范 = 6 条 + 1
    assert sizes[("generate_family", "D0")] == [1, 7] and sizes[("generate_family", "D1")] == [1, 7]
    assert sizes[("generate_family", "D2")] == [1, 7]                   # D2：DEMO01、DEMO02、DEMO04 三个示范
    for c in client.calls:
        text = json.dumps(c["kw"]["input"])
        if n_msgs(c) == 1:
            assert "EXAMPLE" not in text
        else:
            assert text.count("EXAMPLE") >= 2 and c["kw"]["input"][-1]["content"].startswith("TARGET TASK INPUT")
    # 两种方法的指令逐字相同（示范是唯一差别）；shared context 的指令与另两个 mode 不同
    for mode in MODES:
        assert len({c["kw"]["instructions"] for c in client.calls if c["mode"] == mode}) == 1
    assert len({c["kw"]["instructions"] for c in client.calls}) == 3
    # 阶段 1 的 setting_label 来自冻结的共享上下文；阶段 2 收到的就是冻结的那一份
    frozen = json.loads((tmp_path / exp.exp_id / "shared_context" / "K31.frozen.json").read_text(encoding="utf-8"))
    for c in client.calls:
        if c["mode"] == "propose_bundles":
            assert c["target"]["assignments"]["setting_label"] == frozen["setting"]
        if c["mode"] == "generate_family":
            assert c["target"]["shared_belief_context"]["context_id"] == frozen["context_id"]
            assert c["target"]["shared_belief_context"]["backbone"] == frozen["backbone"]
    # 两种方法共用同一份共享上下文
    cands = {arm: [json.loads(l) for l in (tmp_path / exp.exp_id / arm / "candidates.jsonl").read_text(encoding="utf-8").splitlines()]
             for arm in ("zero_shot", "few_shot")}
    assert {c["shared_context_id"] for arm in cands.values() for c in arm} == {frozen["context_id"]}
    for arm, rows in cands.items():
        assert sorted(r["family_id"] for r in rows) == ["K31_D0", "K31_D1", "K31_D2"]
        assert all(r["human_validated"] is False and r["validation_status"] == "needs_human_review" and r["method"] == arm for r in rows)
        assert all(len(r["variants"]) == 4 for r in rows)
    assert all(r["demo_ids"] == [] for r in cands["zero_shot"]) and all(r["demo_ids"] for r in cands["few_shot"])
    # 目录、manifest、prompt 快照
    root = tmp_path / exp.exp_id
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["hashes"]["instructions"].keys() == set(MODES) and manifest["slots"]["K31"]["agent_name"] == "Daniel"
    for m in MODES:
        assert (root / "prompt_snapshots" / f"{m}.txt").read_text(encoding="utf-8") == build_instructions(m)
    assert "sk-" not in "".join(p.read_text(encoding="utf-8") for p in root.rglob("*.json*"))


def test_model_prompt_body_is_sent_verbatim():
    body = load_prompt_v2().rstrip("\n")
    for m in MODES:
        assert build_instructions(m).startswith(body)
    assert "Part B" not in build_instructions("generate_family").split("Caller-side")[0]


def test_shared_context_instruction_forbids_downstream_content():
    s = build_instructions("generate_shared_context")
    for phrase in ("Do NOT include any downstream task", "very last", "answer to any later question", "intermediate result"):
        assert phrase in s


# --------------------------------------------------------------------------- 冻结与重新生成
def test_frozen_context_violation_is_rejected_then_regenerated_with_feedback(cfg, k31, pool, tmp_path):
    def broken(target):
        d = family_output("D1")
        d["story_backbone"] = d["story_backbone"].replace("has just joined", "recently joined")
        return d
    client = RoutedClient({("generate_family", "D1", 1): broken})
    exp = make(cfg, k31, client, pool, tmp_path)
    summary = exp.run(["zero_shot"])
    assert status_map(summary)[("zero_shot", "D1")] == "needs_human_review"
    d1 = [c for c in client.calls if c["level"] == "D1"]
    assert len(d1) == 2 and d1[0]["target"]["revision_feedback"] == [] and any("verbatim" in f for f in d1[1]["target"]["revision_feedback"])
    root = tmp_path / exp.exp_id / "zero_shot" / "families"
    assert (root / "K31_D1.attempt1.json").exists() and (root / "K31_D1.attempt2.json").exists()      # 两次都保留
    rows = [json.loads(l) for l in (tmp_path / exp.exp_id / "zero_shot" / "candidates.jsonl").read_text(encoding="utf-8").splitlines()]
    d1rows = {r["candidate_id"]: r for r in rows if r["family_id"] == "K31_D1"}
    assert set(d1rows) == {"K31_D1_zero_shot_a1", "K31_D1_zero_shot_a2"}
    assert d1rows["K31_D1_zero_shot_a1"]["validation_status"] == "auto_rejected"
    assert any(i["code"] == "frozen_backbone_modified" for i in d1rows["K31_D1_zero_shot_a1"]["issues"])
    assert d1rows["K31_D1_zero_shot_a2"]["validation_status"] == "needs_human_review"


def test_persistent_violation_ends_as_auto_rejected_after_budget(cfg, k31, pool, tmp_path):
    bad = lambda t: family_output("D2") | {"story_backbone": "Completely different story. {{CLAIM_SPAN}}{{BELIEF_INSERTION}} Then more."}   # noqa: E731
    client = RoutedClient({("generate_family", "D2", i): bad for i in (1, 2, 3)})
    summary = make(cfg, k31, client, pool, tmp_path).run(["zero_shot"])
    assert status_map(summary)[("zero_shot", "D2")] == "auto_rejected"
    assert len([c for c in client.calls if c["level"] == "D2"]) == 1 + cfg.sampling.max_family_regenerations
    assert status_map(summary)[("zero_shot", "D0")] == "needs_human_review"        # 其他等级不受影响


def test_invalid_shared_context_is_not_frozen_and_is_regenerated(cfg, k31, pool, tmp_path):
    bad = deep(SHARED)
    bad["shared_context_backbone"] += " Later he plans a watch."
    client = RoutedClient({("generate_shared_context", None, 1): bad})
    exp = make(cfg, k31, client, pool, tmp_path)
    summary = exp.run(["zero_shot"])
    assert client.n("generate_shared_context") == 2
    assert "very last" in " ".join(client.calls[1]["target"]["revision_feedback"])
    assert (tmp_path / exp.exp_id / "shared_context" / "K31.attempt1.json").exists()
    assert summary["shared_context"]["K31"].startswith("SC-")
    a1 = json.loads((tmp_path / exp.exp_id / "shared_context" / "K31.attempt1.json").read_text(encoding="utf-8"))
    assert a1["evaluation"]["decision"] == "rejected"


def test_unusable_shared_context_blocks_downstream_stages(cfg, k31, pool, tmp_path):
    cfg0 = cfg.model_copy(update={"sampling": cfg.sampling.model_copy(update={"max_shared_context_regenerations": 0})})
    bad = deep(SHARED)
    bad["agent_name"] = "Oliver"
    client = RoutedClient({("generate_shared_context", None, 1): bad})
    summary = make(cfg0, k31, client, pool, tmp_path).run()
    assert set(status_map(summary).values()) == {"not_attempted"}
    assert client.n("propose_bundles") == 0 and client.n("generate_family") == 0


# --------------------------------------------------------------------------- 缺级 / 失败状态
def test_infeasible_level_is_recorded_and_not_generated(cfg, k31, pool, tmp_path):
    client = RoutedClient({("propose_bundles", None, 1): propose_output(infeasible=("D1",))})
    summary = make(cfg, k31, client, pool, tmp_path).run()
    sm = status_map(summary)
    assert sm[("zero_shot", "D1")] == "bundle_infeasible" and sm[("few_shot", "D1")] == "needs_human_review"
    assert client.n("generate_family") == 5                            # zero_shot 只生成 D0、D2


def test_bundle_with_structural_error_is_rejected_after_retry(cfg, k31, pool, tmp_path):
    def bad(target):
        o = propose_output()
        o["levels"][2]["auxiliary_operation_count"] = 1                # D2 却只有 1 个操作
        return o
    client = RoutedClient({("propose_bundles", None, 1): bad, ("propose_bundles", None, 2): bad})
    summary = make(cfg, k31, client, pool, tmp_path).run(["zero_shot"])
    assert status_map(summary)[("zero_shot", "D2")] == "bundle_rejected"
    assert status_map(summary)[("zero_shot", "D0")] == "needs_human_review"
    assert client.n("propose_bundles") == 1 + cfg.sampling.max_bundle_regenerations
    assert "auxiliary_operation_count" in " ".join(client.calls[2]["target"]["revision_feedback"])      # calls[0]=shared, [1]=propose#1, [2]=propose#2


def test_needs_revision_from_family_is_generation_failed(cfg, k31, pool, tmp_path):
    rev = {k: None for k in family_output("D1")}
    rev.update(task_mode="generate_family", fact_id="K31", bundle_id="K31-D1", reasoning_demand="D1", status="needs_revision",
               belief_cue_ids=[], auxiliary_operation_types=[], reasoning_chain_aligned=[], reasoning_chain_conflicting=[],
               risk_flags=[], risk_notes="", failure_reason="Cannot realize bundle.")
    client = RoutedClient({("generate_family", "D1", 1): rev})
    summary = make(cfg, k31, client, pool, tmp_path).run(["zero_shot"])
    assert status_map(summary)[("zero_shot", "D1")] == "generation_failed"
    assert len([c for c in client.calls if c["level"] == "D1"]) == 1        # 合规的 needs_revision 不强迫重写


# --------------------------------------------------------------------------- 续跑 / 不覆盖 / manifest
def test_resume_makes_no_new_calls_and_keeps_results(cfg, k31, pool, tmp_path):
    c1 = RoutedClient()
    exp = make(cfg, k31, c1, pool, tmp_path)
    s1 = exp.run()
    before = {p: p.read_bytes() for p in (tmp_path / exp.exp_id).rglob("*.attempt*.json")}
    c2 = RoutedClient()
    s2 = make(cfg, k31, c2, pool, tmp_path).run()
    assert c2.calls == [] and status_map(s1) == status_map(s2)
    assert before == {p: p.read_bytes() for p in (tmp_path / exp.exp_id).rglob("*.attempt*.json")}      # 旧结果一字未改


def test_api_error_is_not_saved_and_is_retried_on_resume(cfg, k31, pool, tmp_path):
    client = RoutedClient({("generate_family", "D1", 1): openai.APIConnectionError(request=REQ)})
    exp = make(cfg, k31, client, pool, tmp_path)
    s1 = exp.run(["zero_shot"])
    assert status_map(s1)[("zero_shot", "D1")] == "generation_failed"
    assert not (tmp_path / exp.exp_id / "zero_shot" / "families" / "K31_D1.attempt1.json").exists()
    err = [json.loads(l) for l in (tmp_path / exp.exp_id / "api_errors.jsonl").read_text(encoding="utf-8").splitlines()]
    assert err[0]["stage"] == "generate_family" and err[0]["error_type"] == "api_error"
    c2 = RoutedClient()
    s2 = make(cfg, k31, c2, pool, tmp_path).run(["zero_shot"])
    assert status_map(s2)[("zero_shot", "D1")] == "needs_human_review"
    assert [(c["mode"], c["level"]) for c in c2.calls] == [("generate_family", "D1")]       # 只补做失败的那一个


def test_manifest_mismatch_is_refused(cfg, k31, pool, tmp_path):
    make(cfg, k31, RoutedClient(), pool, tmp_path).run(["zero_shot"])
    changed = cfg.model_copy(update={"sampling": cfg.sampling.model_copy(update={"max_family_regenerations": 5})})
    with pytest.raises(ExperimentMismatch):
        make(changed, k31, RoutedClient(), pool, tmp_path).run(["zero_shot"])


def test_existing_attempt_files_cannot_be_overwritten(cfg, k31, pool, tmp_path):
    from generation.pipeline_v2 import _write_new
    p = tmp_path / "x.json"
    _write_new(p, {"a": 1})
    with pytest.raises(FileExistsError):
        _write_new(p, {"a": 2})


def test_few_shot_refuses_levels_that_are_not_approved(cfg, k31, pool, tmp_path):
    """选择规则指向 projection 里不存在的示范时，few-shot 运行被拒绝，且没有任何带示范的请求发出。"""
    bad_sel = cfg.demo_selection.model_copy(update={"propose_bundles": ["DEMO01", "DEMO09"]})
    client = RoutedClient()
    with pytest.raises(DemoNotApproved):
        make(cfg.model_copy(update={"demo_selection": bad_sel}), k31, client, pool, tmp_path).run()
    assert all(n_msgs(c) == 1 for c in client.calls)


def test_real_run_is_refused_while_facts_are_not_signed_off(capsys, monkeypatch):
    import argparse
    import run_development
    cfg_, facts_, pool_ = run_development._load()
    unsigned = [f.model_copy(update={"fact_status": "candidate_pending_researcher_signoff"}) for f in facts_]
    monkeypatch.setattr(run_development, "_load", lambda: (cfg_, unsigned, pool_))
    rc = run_development.cmd_run(argparse.Namespace(execute=True, arms=None, allow_unsigned=False))
    assert rc == 1 and "researcher_signed_off" in capsys.readouterr().out          # 在创建任何 API 客户端之前就拒绝


def test_real_run_gate_passes_for_signed_off_facts_without_touching_the_api(monkeypatch, capsys):
    """事实已签署时 cmd_run 会进入运行；这里用桩类替换 DevExperiment，确认路径通顺且不会调用真实 API。"""
    import argparse
    import run_development
    ran = {}

    class StubExperiment:
        def __init__(self, cfg, facts, *, client, pool, **kw):
            ran["facts"] = [f.fact_status for f in facts]

        def run(self, arms):
            ran["arms"] = arms
            return {"experiment_id": "stub", "usage": {}, "slots": []}
    monkeypatch.setattr(run_development, "make_client", lambda: object())
    monkeypatch.setattr(run_development, "DevExperiment", StubExperiment)
    rc = run_development.cmd_run(argparse.Namespace(execute=True, arms=["zero_shot"], allow_unsigned=False))
    assert rc == 0 and ran == {"facts": ["researcher_signed_off"] * 4, "arms": ["zero_shot"]}


def test_the_test_suite_cannot_reach_a_real_api():
    import run_development
    from core.llm_client import make_client
    with pytest.raises(RuntimeError, match="never call a real API"):
        make_client()
    with pytest.raises(RuntimeError, match="never call a real API"):
        run_development.make_client()


# --------------------------------------------------------------------------- 槽位与调用计划
def test_slots_are_deterministic_group_level_and_overrides_are_recorded(cfg, all_facts):
    a, b = assign_group_slots(cfg, all_facts), assign_group_slots(cfg, all_facts)
    assert a == b and set(a) == {"K31", "K32", "K33", "K34"}
    assert a["K31"].exceptions and a["K31"].agent_name == "Daniel" and a["K31"].primary_action_type == "A2"
    assert a["K32"].exceptions == () and a["K31"].group_id == "G_K31"
    assert len({s.agent_name for s in a.values()}) == 4


def test_call_plan_for_four_facts(cfg, all_facts, pool, tmp_path):
    plan = make(cfg, all_facts, None, pool, tmp_path).call_plan()
    assert plan["planned_slots_per_arm"] == {"groups": 4, "families": 12, "stories": 48}
    assert plan["all_arms_total"]["min_typical"] == 4 + 2 * (4 + 12) and plan["stage0_shared_context"]["min"] == 4
