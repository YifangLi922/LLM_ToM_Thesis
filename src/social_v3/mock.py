"""模拟接口与离线全流程。只用开发样例，结果全部标为模拟，从不联网。"""
from __future__ import annotations

import json
import shutil
from pathlib import Path
from types import SimpleNamespace

from core.common import read_jsonl
from social_v3 import render, stages
from social_v3.api import Gateway
from social_v3.generation_request import V3Config
from social_v3.pool import read_csv, write_csv
from social_v3.scoring import report
from social_v3.settings import Run, append, digest, rows


def mock_post(url, key, body):
    """judge 返回全部通过；被测模型按问题内容返回固定的短答。"""
    if "response_format" in body:
        required = json.loads(body["messages"][1]["content"])["required"]
        ratings = [{**r, "rating": "3" if r["criterion"] in ("C1", "C3", "C9") else "Pass", "evidence": "", "issue": "",
                    "alternative": "", "affected_module": ""} for r in required]
        content = json.dumps({"ratings": ratings})
    else:
        content = "mock answer"
    reasoning = 5 if (body.get("reasoning") or {}).get("enabled") or (body.get("reasoning") or {}).get("effort") else 0
    return 200, {"model": body["model"], "provider": (body.get("provider") or {}).get("order", [None])[0],
                 "choices": [{"message": {"content": content}, "finish_reason": "stop"}],
                 "usage": {"prompt_tokens": 10, "completion_tokens": 10, "cost": 0.0,
                           "completion_tokens_details": {"reasoning_tokens": reasoning}}}


class MockOpenAI:
    def __init__(self, output: dict):
        text = json.dumps({"result": output})
        self.responses = SimpleNamespace(create=lambda **_: SimpleNamespace(
            status="completed", output_text=text, usage=None, model="mock"))


def development_facts(cfg: V3Config) -> list[tuple[dict, dict]]:
    out = []
    for i, row in enumerate(read_jsonl(cfg.samples)):
        inp = row["inputs"]
        aliases = {"world": [inp["world_value"]], "alternative": [inp["alternative_value"]]}
        out.append(({"fact_id": inp["fact_id"], "priority": i + 1, "inputs": inp, "aliases": aliases, "record_hash": digest(inp)},
                    row["output"]))
    return out


def dev_review_sheet(cfg: V3Config, run: Run) -> Path:
    """把 5 个开发样例渲染成供研究者确认的可读材料（这是给人看的真实待办，不是模拟结果）。"""
    for fact, output in development_facts(cfg):
        if fact["fact_id"] not in stages.latest(run):
            append(run.locked, fact)
            append(run.generations, {"fact_id": fact["fact_id"], "revision": 0, "output": output, "response": {"status": "sample"}})
    stages.render_all(run)
    stages.export_review(run)
    return run.dir


def selftest(cfg: V3Config, settings: dict, root: Path) -> dict:
    """渲染 → 模拟评审 → 模拟裁决 → 冻结 → 模拟测试 → 评分 → 报告。"""
    from social_v3 import evaluate, review

    settings = {**settings, "development_facts": [], "prices": {**settings["prices"], cfg.model_id: [1.0, 1.0]}}
    run = Run(settings, "_selftest", root)
    if run.dir.exists():
        for f in run.dir.rglob("*"):
            f.chmod(0o666 if f.is_file() else 0o777)
        shutil.rmtree(run.dir)
    dev_review_sheet(cfg, run)
    gateway = Gateway(run, 1000.0, post=mock_post, sleep=lambda _: None)
    stages.review_all(run, gateway, Path(cfg.prompt).parents[2] / settings["rubric"])
    stages.export_review(run)
    table = read_csv(run.queue)
    for r in table:
        r.update(decision="pass", reviewer="MOCK", knower_cue_control_feasible="y", same_knower_as_s1="y", exploration_feasible="y")
    write_csv(run.queue, stages.QUEUE_COLUMNS, table)
    manifest = stages.freeze(cfg, run)
    summary = evaluate.evaluate(run, gateway, 1)
    report(run, mock=True)
    return {"families": manifest["n_families"], "requests_per_config": manifest["n_requests"],
            "total_requests": summary["planned"], "answered": summary["by_status"], "dir": str(run.dir),
            "rows": len(rows(run.responses)), "variants_per_family": len(render.variants())}
