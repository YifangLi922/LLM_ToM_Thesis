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
MAX_CONSECUTIVE_FAILURES = 3       # 同一 judge 连续超时 / 截断 / 格式错误达到此数即暂停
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


def judge_notes(rubric: Path) -> dict[str, str]:
    """rubric 里 <!-- judge:阶段 --> 标记之间的通用说明。"""
    text = rubric.read_text(encoding="utf-8")
    return {k: v.strip() for k, v in re.findall(r"<!-- judge:(\w+) -->(.*?)<!-- /judge -->", text, re.S)}


def rubric_hash(rubric: Path) -> str:
    """发给 judge 的评分文字的版本号；评审记录按它隔离。"""
    ids = {f"C{i}" for i in range(1, 12)}
    return digest([INSTRUCTION, criteria_text(rubric, ids), judge_notes(rubric)])[:12]


def required(phase: str, endings_cues: list[tuple[str, str]]) -> list[dict[str, str]]:
    table = {"isolated": ISOLATED, "cue": CUE, "informed": INFORMED}[phase]
    return [{"criterion": c, "ending": e, "cue": cue} for e, cue in endings_cues for c in table[e]]


def isolated_payloads(inp: dict, out: dict) -> list[dict[str, Any]]:
    """5 个独立会话，均为 implicit conflicting；不给目标答案和其他版本。"""
    payloads = []
    for ending, cue in (("S0", "none"), ("S1", "experience"), ("S1", "source"), ("S2", "experience"), ("S2", "source")):
        real_cue = None if cue == "none" else cue
        qs = [out["q1"], out[ending.lower()]["q2"]] + ([out[ending.lower()]["q2k"]] if ending != "S0" else [])
        people = {"person_A": inp["agent_name"], **({} if ending == "S0" else {"person_B": inp["knower_name"]})}
        payloads.append({"phase": "isolated", "story": render.story(inp, out, ending, "conflicting", "implicit", real_cue),
                         **people, "questions": qs, "required": required("isolated", [(ending, cue)])})
    return payloads


def cue_payloads(inp: dict, out: dict) -> list[dict[str, Any]]:
    """4 个独立会话：初次评审之后才给出核实事实，只问这一条线索能否支持 B 知道它。"""
    return [{"phase": "cue", "story": render.story(inp, out, ending, "conflicting", "implicit", cue),
             "cue_type": cue, "knower_cue_text": out[f"knower_cue_{cue}"],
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
            "knower_cues": {"experience": out["knower_cue_experience"], "source": out["knower_cue_source"]},
            "stories": stories, "questions_and_intended_answers": keys, "required": required("informed", pairs)}


def cross_payload(inp: dict, out: dict) -> dict[str, Any]:
    """分块评审后的跨结尾一致性检查：只要 C7、C11 各结尾一条，不重评全部标准。"""
    full = informed_payload(inp, out)
    full["task"] = "cross"
    stories = {k: v for k, v in full["stories"].items() if ".conflicting.implicit" in k}
    return {**full, "stories": stories,
            "questions_and_intended_answers": [k for k in full["questions_and_intended_answers"] if k["variant"] in stories],
            "required": [{"criterion": c, "ending": e, "cue": "none" if e == "S0" else "both"}
                         for e in ("S0", "S1", "S2") for c in ("C7", "C11")]}


def chunk_payloads(inp: dict, out: dict) -> list[dict[str, Any]]:
    chunks = [{**informed_payload(inp, out, (e,)), "task": f"chunk_{e}"} for e in ("S0", "S1", "S2")]
    del chunks[0]["knower_cues"], chunks[0]["person_B"]       # S0 里没有 B
    return chunks + [cross_payload(inp, out)]


def plan_payloads(judge: dict, inp: dict, out: dict) -> list[dict[str, Any]]:
    informed = chunk_payloads(inp, out) if judge.get("chunk_informed") else [informed_payload(inp, out)]
    return isolated_payloads(inp, out) + cue_payloads(inp, out) + informed


def judge_body(judge: dict, rubric: Path, payload: dict) -> dict[str, Any]:
    task = payload.get("task")       # 只有分块评审和跨结尾检查带 task
    ids = set() if task == "cross" else {r["criterion"] for r in payload["required"]}
    notes = judge_notes(rubric)
    if task == "cross":       # 独立说明：自带 C7、C11 的跨结尾定义，不用评分表原文和完整评审说明
        system = INSTRUCTION + notes["cross"] + f"\n\nGeneral notes:\n{notes['all']}"
    else:
        keys = ("cue",) if payload["phase"] == "cue" else ("all", "chunk", task) if task else ("all", payload["phase"])
        extra = "\n".join(notes[k] for k in keys if k in notes)
        system = INSTRUCTION + criteria_text(rubric, ids) + (f"\n\nGeneral notes:\n{extra}" if extra else "")
    body = {"model": judge["model"], "max_tokens": judge["max_tokens"],
            "messages": [{"role": "system", "content": system},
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


def missing_ratings(required_items: list[dict], ratings: list[dict] | None) -> list[str]:
    """required 里没有得到有效评分的条目（S0 不区分 cue；"both" 覆盖两种 cue）。"""
    missing = []
    for r in required_items:
        valid = ("1", "2", "3", "Unclear") if r["criterion"] in NUMERIC else ("Pass", "Fail", "Unclear", "NA")
        if not any(x["criterion"] == r["criterion"] and x["ending"] == r["ending"] and x["rating"] in valid
                   and (r["ending"] == "S0" or x["cue"] in (r["cue"], "both")) for x in ratings or []):
            missing.append(f"{r['ending']}.{r['criterion']}/{r['cue']}")
    return missing


def send(gateway: Gateway, judge: dict, payload: dict, body: dict, label: str, version: str) -> dict[str, Any]:
    """发送一条评审请求并记录；评分不齐全的不算成功。"""
    result = gateway.chat(body)
    ratings = _parse(result["content"]) if result["status"] == "valid" else None
    missing = missing_ratings(payload["required"], ratings)
    status = result["status"] if result["status"] != "valid" else "unparseable" if ratings is None \
        else "incomplete" if missing else "ok"
    split = payload["phase"] == "informed" and result["status"] == "truncated" and len(payload["stories"]) > 10 \
        and not judge.get("chunk_informed")
    row = {"label": label, "judge": judge["id"], "phase": payload["phase"], "request_hash": digest(body),
           "rubric_hash": version, "ok": status == "ok", "status": status, "missing": missing,
           "superseded": split, "ratings": ratings,
           "response": {k: result[k] for k in ("status", "usage", "cost_usd", "model", "provider", "error",
                                               "elapsed_s", "attempts")},
           "raw": result["content"]}
    append(gateway.run.reviews, row)
    gateway.failures[judge["id"]] = 0 if status == "ok" else gateway.failures[judge["id"]] + 1
    return row


def run_review(gateway: Gateway, rubric: Path, judge: dict, inp: dict, out: dict, label: str,
               used: list | None = None) -> str:
    """对一个题族跑一位 judge。返回 ok，或失败原因（缺评分为 incomplete）。

    成功且评分齐全的调用按请求哈希缓存，重跑不重复扣费；复用时也记到当前 label 和 rubric 版本下。
    used 收集本次用到的记录，调用方只看这些记录，旧版评分不会混入。
    """
    version = rubric_hash(rubric)
    queue = plan_payloads(judge, inp, out)
    failure = "ok"
    while queue:
        payload = queue.pop(0)
        body = judge_body(judge, rubric, payload)
        h = digest(body)
        with gateway.request_lock(h):       # 并发的相同请求只发一次
            logged = rows(gateway.run.reviews)
            hit = next((r for r in logged if r["ok"] and r["request_hash"] == h
                        and not missing_ratings(payload["required"], r["ratings"])), None)
            if hit:
                row = {**{k: v for k, v in hit.items() if k != "at"}, "label": label, "rubric_hash": version, "cached": True}
                if not any(r["ok"] and r["request_hash"] == h and r["label"] == label
                           and r.get("rubric_hash") == version for r in logged):
                    append(gateway.run.reviews, row)
            elif gateway.failures[judge["id"]] >= MAX_CONSECUTIVE_FAILURES:
                return "halted"          # 连续失败：不再向这位 judge 发新请求，等研究者看原因
            else:
                row = send(gateway, judge, payload, body, label, version)
                split = row["superseded"]
                status = row["status"]
                if split:       # 整体评审被截断：按结尾分块
                    queue += chunk_payloads(inp, out)
                elif status != "ok":
                    failure = status
        if used is not None:
            used.append(row)
    return failure


def concerning(x: dict) -> bool:
    valid = ("1", "2", "3", "Unclear") if x["criterion"] in NUMERIC else ("Pass", "Fail", "Unclear", "NA")
    return x["rating"] not in valid or x["rating"] in ("Fail", "Unclear", "1")


def summarize(review_rows: list[dict], label: str, judges: list[str], version: str | None = None) -> dict[str, dict]:
    """按结尾归并某一 rubric 版本的全部记录。任何一条 Fail / Unclear / 1 分都保留，后来的 Pass 不能覆盖；
    缺评分或有未成功的请求也交研究者复核。"""
    mine = [r for r in review_rows if r["label"] == label and (version is None or r.get("rubric_hash") == version)]
    done = {r["request_hash"] for r in mine if r["ok"] and "request_hash" in r}
    result = {}
    for ending in ("S0", "S1", "S2"):
        concerns, missing, inferences = [], [], []
        for judge in judges:
            own = [r for r in mine if r["judge"] == judge]
            if any(not r["ok"] and not r.get("superseded") and r.get("request_hash") not in done for r in own):
                missing.append(f"{judge}:request_incomplete")
            got = [(r.get("phase", ""), x) for r in own for x in r["ratings"] or [] if x["ending"] == ending]
            for cue in (("none",) if ending == "S0" else ("experience", "source")):
                for crit in sorted({*ISOLATED[ending], *CUE.get(ending, ()), *INFORMED[ending]}):
                    found = [(p, x) for p, x in got if x["criterion"] == crit
                             and (ending == "S0" or x["cue"] in (cue, "both", "none"))]
                    if not found:
                        missing.append(f"{judge}:{crit}/{cue}")
                    for phase, x in found:
                        text = f"{judge}[{phase}] {crit}/{cue}={x['rating']}: {x.get('issue', '')} [{x.get('evidence', '')}]"
                        if concerning(x):
                            concerns.append(text)
                        elif x["rating"] == "2" or str(x.get("issue", "")).startswith("Outside-cue:"):
                            inferences.append(text)
        result[ending] = {"provisional": "review" if concerns or missing else "provisional_pass",
                          "concerns": " || ".join(dict.fromkeys(concerns)), "missing": " ".join(dict.fromkeys(missing)),
                          "notes": " || ".join(dict.fromkeys(inferences))}
    return result
