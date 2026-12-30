"""测试计划、预检、被测模型调用（可续跑）。"""
from __future__ import annotations

import json
import random
from concurrent.futures import ThreadPoolExecutor
from typing import Any

from core.common import file_sha256, read_jsonl
from social_v3.api import BudgetExceeded, Gateway
from social_v3.settings import Run, StageError, append, digest, rows


def plan(run: Run, facts: int | None, samples: int, from_frozen: bool = False) -> dict[str, Any]:
    configs = run.s["evaluated"]
    if from_frozen:
        answers = rows(run.frozen / "answers.jsonl")
        if not answers:
            raise StageError("还没有冻结题集")
        facts = len({a["fact_id"] for a in answers})
        probes = sum(a["question_id"] == "probe" for a in answers)
        core = len(answers) - probes
    else:
        core, probes = 77 * facts, 2 * facts
    per_config = (core + probes) * samples
    cost, unknown = 0.0, []
    for m in configs:
        price = run.s["prices"].get(m["model"])
        if not price:
            unknown.append(m["model"])
            continue
        # 估算：输入约 250 token；输出非推理约 10、推理约 600。实际以预检用量为准。
        out_tokens = 600 if (m.get("reasoning") or {}).get("enabled") or (m.get("reasoning") or {}).get("effort") else 10
        cost += per_config * (250 * price[0] + out_tokens * price[1]) / 1e6
    return {"facts": facts, "samples": samples, "configs": len(configs), "core_requests": core * len(configs) * samples,
            "probe_requests": probes * len(configs) * samples, "total_requests": per_config * len(configs),
            "rough_eval_cost_usd": round(cost, 2), "unpriced": unknown,
            "judge_calls_estimate": facts * 10 * len(run.s["judges"]), "generator_calls_at_least": facts}


def body_for(model: dict, messages: list[dict]) -> dict[str, Any]:
    body: dict[str, Any] = {"model": model["model"], "messages": messages, "max_tokens": model["max_tokens"]}
    if model.get("reasoning") is not None:
        body["reasoning"] = model["reasoning"]
    if model.get("provider"):
        body["provider"] = {"order": [model["provider"]], "allow_fallbacks": False}
    return body


def mode_check(model: dict, result: dict) -> str:
    """推理开关是否得到回传数据的印证。"""
    wanted = model.get("reasoning")
    if wanted is None:
        return "not_requested"
    tokens = ((result.get("usage") or {}).get("completion_tokens_details") or {}).get("reasoning_tokens")
    observed = bool(tokens) or bool(result.get("reasoning"))
    if wanted.get("enabled") is False:
        return "mismatch" if observed else ("confirmed" if tokens == 0 else "unconfirmed")
    return "confirmed" if observed else "unconfirmed"


def routed_ok(model: dict, result: dict) -> bool:
    served = result.get("provider")
    return not model.get("provider") or not served or served.lower().replace(".", "") == model["provider"].lower().replace(".", "")


def _send(gateway: Gateway, model: dict, messages: list[dict]) -> dict:
    result = gateway.chat(body_for(model, messages))
    if result["status"] == "valid" and not routed_ok(model, result):
        result["status"] = "route_mismatch"
    result["mode_check"] = mode_check(model, result)
    return result


def evaluate(run: Run, gateway: Gateway, samples: int) -> dict[str, Any]:
    manifest_path = run.frozen / "manifest.json"
    if not manifest_path.exists():
        raise StageError("先冻结题集再测试")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    for name, h in manifest["hashes"].items():
        if file_sha256(run.frozen / name) != h:
            raise StageError(f"冻结文件 {name} 被改动过")
    requests = rows(run.frozen / "requests.jsonl")
    done = {r["key"] for r in rows(run.responses) if r["status"] == "valid"}
    jobs = []
    for model in run.s["evaluated"]:
        for sample in range(samples):
            for q in requests:
                key = f"{model['id']}|{digest(body_for(model, q['messages']))}|{q['request_id']}|{sample}"
                if key not in done:
                    jobs.append((model, sample, q, key))
    random.Random(f"{run.s['shuffle_seed']}|eval").shuffle(jobs)
    stopped: dict[str, str] = {}
    counts: dict[str, int] = {}

    def work(job):
        model, sample, q, key = job
        if model["id"] in stopped or "budget" in stopped:
            return
        try:
            result = _send(gateway, model, q["messages"])
        except BudgetExceeded as e:
            stopped["budget"] = str(e)
            return
        append(run.responses, {"key": key, "config": model["id"], "sample": sample, "request_id": q["request_id"], **result})
        counts[result["status"]] = counts.get(result["status"], 0) + 1
        if result["status"] in ("fatal_error", "route_mismatch"):
            stopped[model["id"]] = f"{result['status']}: provider={result['provider']} {result['error'] or ''}"

    with ThreadPoolExecutor(max_workers=run.s["workers"]) as ex:
        list(ex.map(work, jobs))
    return {"planned": len(requests) * len(run.s["evaluated"]) * samples, "already_done": len(done), "sent": sum(counts.values()),
            "by_status": counts, "stopped": stopped, "spent_usd_total": round(gateway.spent, 4)}


def preflight(run: Run, gateway: Gateway, cfg) -> list[dict]:
    """用开发材料各发一次：生成器、三位 judge、七个配置。"""
    from social_v3 import review
    from social_v3.generation_request import build_request, load_demos, whitelist
    from social_v3.stages import request_message

    inputs, output = load_demos(cfg)[0]
    results = []

    def note(role: str, name: str, result: dict, **extra):
        row = {"role": role, "name": name, "status": result["status"], "served_model": result.get("model"),
               "provider": result.get("provider"), "cost_usd": result["cost_usd"], "usage": result.get("usage"),
               "error": result.get("error"), **extra}
        append(run.preflight, row)
        results.append(row)

    # 生成器只用开发材料试：把请求里的目标换成 K30，正式知识不在预检中造题
    body = build_request(cfg, run.s["first_batch"][0])
    dev = {r["inputs"]["fact_id"]: r["inputs"] for r in read_jsonl(cfg.samples)}["K30"]
    body["input"][-1] = {"role": "user", "content": json.dumps(whitelist(dev), ensure_ascii=False, indent=2)}
    gen = gateway.responses(body)
    note("generator", cfg.model_id, gen, parsed=_parses_generation(gen))
    payload = review.isolated_payloads(inputs, output)[0]
    for judge in run.s["judges"]:
        r = gateway.chat(review.judge_body(judge, _rubric(run), payload))
        note("judge", judge["id"], r, parsed=r["status"] == "valid" and review._parse(r["content"]) is not None)
    messages = request_message(None, inputs["q0"], run.s["answer_instruction"])
    for model in run.s["evaluated"]:
        r = _send(gateway, model, messages)
        note("evaluated", model["id"], r, mode_check=r["mode_check"], answer=r["content"])
    return results


def _parses_generation(result: dict) -> bool:
    from social_v3.generation_request import GeneratorEnvelope
    try:
        GeneratorEnvelope.model_validate(json.loads(result["content"] or ""))
        return True
    except ValueError:
        return False


def _rubric(run: Run):
    from core.common import REPO_ROOT
    return REPO_ROOT / run.s["rubric"]
