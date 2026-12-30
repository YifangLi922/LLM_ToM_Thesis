"""三位 judge 的两阶段材料评审（隔离阶段中 C3 单独成题）：请求组装、结果归并（只看题目质量，从不看被测模型的表现）。"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Literal

from openai.lib._pydantic import to_strict_json_schema
from pydantic import BaseModel, ConfigDict

from social_v3 import render
from social_v3.api import Gateway
from social_v3.settings import append, digest, rows

NUMERIC = ("C1", "C3", "C9")
ISOLATED = {"S0": ("C1", "C2", "C9"), "S1": ("C1", "C2", "C9"), "S2": ("C1", "C2", "C9")}
CUE = {"S1": ("C3",), "S2": ("C3",)}       # 隔离评线索：单一故事 + 核实事实，不给答案和另一种线索
INFORMED = {"S0": ("C7", "C8", "C10", "C11"), "S1": ("C4", "C5", "C7", "C8", "C10", "C11"),
            "S2": ("C6", "C7", "C8", "C10", "C11")}

INSTRUCTION = (
    "Review the supplied stimulus against the applicable criteria. Evaluate how the wording supports the intended "
    "interpretation. For each concern, give the smallest relevant text span, its consequence and any equally plausible "
    "answer. Distinguish an alternative supported by the story from an imagined complication. Return one record per "
    "applicable criterion for every ending and cue listed in `required`. Do not rewrite the story or use your success at "
    "answering it as a validity test.\n\nRate C1, C3 and C9 as \"1\", \"2\", \"3\" or \"Unclear\". Rate every other criterion "
    "as \"Pass\", \"Fail\", \"Unclear\" or \"NA\" (only when inapplicable).\n\nCriteria:\n"
)


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Rating(_Strict):
    criterion: Literal["C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8", "C9", "C10", "C11"]
    ending: Literal["S0", "S1", "S2"]
    cue: Literal["experience", "source", "none", "both"]
    rating: Literal["1", "2", "3", "Pass", "Fail", "Unclear", "NA"]
    evidence: str
    issue: str
    alternative: str
    affected_module: str


class Review(_Strict):
    ratings: list[Rating]


def criteria_text(rubric: Path, ids: set[str]) -> str:
    """只摘取评分标准表里的相关行；校准改动、取材说明等绝不发给 judge。"""
    table = {}
    for line in rubric.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\|\s*(C\d+)\s*\|\s*[^|]*\|\s*(.+?)\s*\|\s*$", line)
        if m:
            table[m.group(1)] = m.group(2).replace("**", "")
    return "\n".join(f"{c}: {table[c]}" for c in sorted(ids, key=lambda c: int(c[1:])))


def required(phase: str, endings_cues: list[tuple[str, str]]) -> list[dict[str, str]]:
    table = {"isolated": ISOLATED, "cue": CUE, "informed": INFORMED}[phase]
    return [{"criterion": c, "ending": e, "cue": cue} for e, cue in endings_cues for c in table[e]]


def isolated_payloads(inp: dict, out: dict) -> list[dict[str, Any]]:
    """5 个独立会话，均为 implicit conflicting；不给目标答案和其他版本。"""
    payloads = []
    for ending, cue in (("S0", "none"), ("S1", "experience"), ("S1", "source"), ("S2", "experience"), ("S2", "source")):
        real_cue = None if cue == "none" else cue
        qs = [out["q1"], out[ending.lower()]["q2"]] + ([out[ending.lower()]["q2k"]] if ending != "S0" else [])
        payloads.append({"phase": "isolated", "story": render.story(inp, out, ending, "conflicting", "implicit", real_cue),
                         "questions": qs, "required": required("isolated", [(ending, cue)])})
    return payloads


def cue_payloads(inp: dict, out: dict) -> list[dict[str, Any]]:
    """4 个独立会话：初次评审之后才给出核实事实，只问这一条线索能否支持 B 知道它。"""
    return [{"phase": "cue", "story": render.story(inp, out, ending, "conflicting", "implicit", cue),
             "verified_fact": inp["claim_aligned"], "scope": inp["scope"], "person_B": inp["knower_name"],
             "required": required("cue", [(ending, cue)])}
            for ending in ("S1", "S2") for cue in ("experience", "source")]


def informed_payload(inp: dict, out: dict, endings: tuple[str, ...] = ("S0", "S1", "S2")) -> dict[str, Any]:
    table = [{k: r[k] for k in ("ending", "alignment", "explicitness", "cue", "question_id", "question", "gold", "story")}
             for r in render.render_family(inp, out) if r["ending"] in endings or (r["ending"] == "probe" and "S2" in endings)]
    stories: dict[str, str] = {}
    for r in table:
        vid = ".".join(str(x) for x in (r["ending"], r["alignment"], r["explicitness"], r["cue"]) if x)
        stories[vid] = r.pop("story")
        r["variant"] = vid
    keys = [{k: r[k] for k in ("variant", "question_id", "question", "gold")} for r in table]
    pairs = [(e, c) for e in endings for c in (("none",) if e == "S0" else ("experience", "source"))]
    return {"phase": "informed", "verified_fact": inp["claim_aligned"], "scope": inp["scope"], "world_value": inp["world_value"],
            "alternative_value": inp["alternative_value"], "person_A": inp["agent_name"], "person_B": inp["knower_name"],
            "stories": stories, "questions_and_intended_answers": keys, "required": required("informed", pairs)}


def judge_body(judge: dict, rubric: Path, payload: dict) -> dict[str, Any]:
    ids = {r["criterion"] for r in payload["required"]}
    body = {"model": judge["model"], "max_tokens": judge["max_tokens"],
            "messages": [{"role": "system", "content": INSTRUCTION + criteria_text(rubric, ids)},
                         {"role": "user", "content": json.dumps(payload, ensure_ascii=False, indent=2)}],
            "response_format": {"type": "json_schema", "json_schema": {
                "name": "review", "strict": True, "schema": to_strict_json_schema(Review)}}}
    if judge.get("reasoning"):
        body["reasoning"] = judge["reasoning"]
    if judge.get("provider"):
        body["provider"] = {"order": [judge["provider"]], "allow_fallbacks": False}
    return body


def _parse(content: str) -> list[dict] | None:
    from review.judge_client import _extract_json
    try:
        return Review.model_validate(_extract_json(content)).model_dump()["ratings"]
    except ValueError:
        return None


def run_review(gateway: Gateway, rubric: Path, judge: dict, inp: dict, out: dict, label: str) -> str:
    """对一个题族跑一位 judge；成功的调用按请求哈希缓存，重跑不重复扣费。返回 ok 或失败原因。"""
    done = {r["request_hash"]: r for r in rows(gateway.run.reviews) if r["ok"]}
    queue = [("isolated", p) for p in isolated_payloads(inp, out)] + [("cue", p) for p in cue_payloads(inp, out)]
    queue.append(("informed", informed_payload(inp, out)))
    failure = "ok"
    while queue:
        phase, payload = queue.pop(0)
        body = judge_body(judge, rubric, payload)
        h = digest(body)
        if h in done:
            continue
        result = gateway.chat(body)
        ratings = _parse(result["content"]) if result["status"] == "valid" else None
        append(gateway.run.reviews, {"label": label, "judge": judge["id"], "phase": phase, "request_hash": h,
                                     "ok": ratings is not None, "ratings": ratings,
                                     "response": {k: result[k] for k in ("status", "usage", "cost_usd", "model", "provider", "error")},
                                     "raw": result["content"]})
        if ratings is None:
            if phase == "informed" and result["status"] == "truncated" and len(payload["stories"]) > 10:
                queue += [("informed", informed_payload(inp, out, (e,))) for e in ("S0", "S1", "S2")]     # 按结尾分块
                cross = informed_payload(inp, out)
                cross["stories"] = {k: v for k, v in cross["stories"].items() if ".conflicting.implicit" in k}
                cross["note"] = "Cross-ending consistency check: same B, same cues, same scope across endings."
                queue.append(("informed", cross))
                continue
            failure = result["status"] if result["status"] != "valid" else "unparseable"
    return failure


def summarize(review_rows: list[dict], label: str, judges: list[str]) -> dict[str, dict]:
    """按结尾归并。任何 Fail / Unclear / 1 分 / 缺失都交研究者复核；多数票不能抵消具体问题。"""
    mine = [r for r in review_rows if r["label"] == label and r["ok"]]
    result = {}
    for ending in ("S0", "S1", "S2"):
        concerns, missing, inferences = [], [], []
        for judge in judges:
            got = {(x["criterion"], x["cue"]): x for r in mine if r["judge"] == judge for x in r["ratings"] if x["ending"] == ending}
            for cue in (("none",) if ending == "S0" else ("experience", "source")):
                for crit in sorted({*ISOLATED[ending], *CUE.get(ending, ()), *INFORMED[ending]}):
                    x = got.get((crit, cue)) or got.get((crit, "both")) or (got.get((crit, "none")) if ending == "S0" else None)
                    if x is None:
                        missing.append(f"{judge}:{crit}/{cue}")
                        continue
                    valid = x["rating"] in (("1", "2", "3", "Unclear") if crit in NUMERIC else ("Pass", "Fail", "Unclear", "NA"))
                    text = f"{judge} {crit}/{cue}={x['rating']}: {x['issue']} [{x['evidence']}]"
                    if not valid or x["rating"] in ("Fail", "Unclear", "1"):
                        concerns.append(text)
                    elif x["rating"] == "2":
                        inferences.append(text)
        result[ending] = {"provisional": "review" if concerns or missing else "provisional_pass",
                          "concerns": " || ".join(concerns), "missing": " ".join(missing), "notes": " || ".join(inferences)}
    return result
