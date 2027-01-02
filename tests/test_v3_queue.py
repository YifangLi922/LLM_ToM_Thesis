"""按 fact_id 限定生成、失败暂停、新版本不继承裁决、报告里的版本标注。全部离线。"""
import copy
import json
from types import SimpleNamespace

import pytest

from core.common import read_jsonl
from social_v3 import family_report, mock, pool, render, stages
from social_v3.api import Gateway
from social_v3.generation_request import load_config, target_inputs
from social_v3.settings import Run, StageError, append, load_settings, rows

CFG = load_config()
SETTINGS = load_settings()
SETTINGS = {**SETTINGS, "prices": {**SETTINGS["prices"], CFG.model_id: [2.0, 10.0]}}
SAMPLE = {r["inputs"]["fact_id"]: r for r in read_jsonl(CFG.samples)}["K28"]
IDS = ("V3_E1_1", "V3_D4_3", "V3_A3_1")


def _run(tmp_path):
    run = Run(SETTINGS, "r", tmp_path)
    for i, fid in enumerate(IDS):
        append(run.locked, {"fact_id": fid, "priority": i, "inputs": target_inputs(CFG, fid),
                            "aliases": {"world": ["x"], "alternative": ["y"]}})
    return run


def _client(sent, fail=()):
    def create(**body):
        from openai import APITimeoutError
        fid = json.loads(body["input"][-1]["content"])["fact_id"]
        sent.append(fid)
        if fid in fail:
            raise APITimeoutError(request=None)
        return mock.MockOpenAI(SAMPLE["output"]).responses.create()
    return SimpleNamespace(responses=SimpleNamespace(create=create))


def test_only_the_named_ids_are_sent_and_failures_are_held(tmp_path):
    run, sent = _run(tmp_path), []
    gateway = Gateway(run, 100, openai_client=_client(sent, fail=("V3_E1_1",)))
    stages.generate(CFG, run, gateway, ["V3_E1_1"])
    assert sent == ["V3_E1_1"] and rows(run.holds)[-1]["action"] == "hold"
    for bad in (["V3_D4_3", "V3_E1_1"], ["V3_D4_3", "V3_D4_3"], ["V3_D4_3", "V3_B1_1"], []):
        with pytest.raises(StageError):
            stages.generate(CFG, run, gateway, bad)
    assert sent == ["V3_E1_1"]                                  # 整批拒绝，一条也没发
    stages.generate(CFG, run, gateway, ["V3_D4_3"])
    assert sent == ["V3_E1_1", "V3_D4_3"]                       # 不会顺带重发失败条目
    with pytest.raises(StageError, match="已有生成结果"):
        stages.generate(CFG, run, gateway, ["V3_D4_3"])
    stages.set_hold(run, "V3_E1_1", "release", "approved")
    stages.generate(CFG, run, gateway, ["V3_E1_1"])             # 解除后再超时：重新暂停
    assert stages.blocked(run, "V3_E1_1").startswith("已暂停")


def test_legacy_failure_without_hold_record_is_blocked(tmp_path):
    run = _run(tmp_path)
    append(run.generations, {"fact_id": "V3_E1_1", "revision": 0, "output": None, "response": {"status": "timeout"}})
    with pytest.raises(StageError, match="尚未解除"):
        stages.generation_queue(CFG, run, ["V3_E1_1"])


def test_new_version_does_not_inherit_decisions_and_history_is_kept(tmp_path):
    run = Run(SETTINGS, "r", tmp_path)
    inp, out = SAMPLE["inputs"], copy.deepcopy(SAMPLE["output"])
    append(run.locked, {"fact_id": "K28", "inputs": inp, "aliases": {"world": ["x"], "alternative": ["y"]}})
    append(run.generations, {"fact_id": "K28", "revision": 0, "output": out, "response": {}})
    stages.export_review(run)
    table = pool.read_csv(run.queue)
    for r in table:
        r.update(decision="pass", reviewer="t")
    pool.write_csv(run.queue, stages.QUEUE_COLUMNS, table)
    stages.export_review(run)
    assert [r["decision"] for r in pool.read_csv(run.queue)] == ["pass"] * 3
    changed = copy.deepcopy(out)
    changed["s2"]["message"] = '"A different message."'          # S0、S1 的文字没变
    append(run.generations, {"fact_id": "K28", "revision": 1, "output": changed, "response": {}})
    stages.export_review(run)
    assert [r["decision"] for r in pool.read_csv(run.queue)] == [""] * 3
    assert [r["decision"] for r in rows(run.decision_history)] == ["pass"] * 3


def test_review_can_be_limited_to_named_facts(tmp_path):
    run = Run(SETTINGS, "r", tmp_path)
    for fid in ("K28", "K30"):
        sample = {r["inputs"]["fact_id"]: r for r in read_jsonl(CFG.samples)}[fid]
        append(run.locked, {"fact_id": fid, "inputs": sample["inputs"], "aliases": {"world": [], "alternative": []}})
        append(run.generations, {"fact_id": fid, "revision": 0, "output": sample["output"], "response": {}})
    rubric = CFG.prompt.parent / "evaluation_rubric_v3_draft.md"
    log = stages.review_all(run, Gateway(run, 100, post=mock.mock_post), rubric, only=("K30",))
    assert len(log) == 3 and all(line.startswith("K30@") for line in log)
    with pytest.raises(StageError):
        stages.review_all(run, None, rubric, only=("V3_E1_1",))


def test_prompt_label_comes_from_the_record_not_the_revision_number():
    first = {"revision": 0, "prompt": "generator_model_prompt_v3_2.md"}
    assert family_report.version_label(first) == "prompt v3.2，首次生成"
    assert family_report.version_label({"revision": 1, "prompt": "generator_model_prompt_v3_2.md"}) == "prompt v3.2，第 1 次修订"
    assert family_report.version_label({"revision": 0}) == "prompt 版本未记录，首次生成"


def test_possessive_of_the_right_actor_is_not_a_swapped_actor():
    inp, out = SAMPLE["inputs"], copy.deepcopy(SAMPLE["output"])
    codes = lambda: {i.code for i in render.check_family(inp, out) if i.level == "error"}
    out["s2"]["q2"] = f"What date will {inp['agent_name']}'s entry show?"
    assert "actor_swapped" not in codes()
    out["s2"]["q2"] = f"What date will {inp['knower_name']}'s entry show for {inp['agent_name']}?"
    assert "actor_swapped" in codes()
