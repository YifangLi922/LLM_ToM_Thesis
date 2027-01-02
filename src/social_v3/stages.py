"""造题 → 渲染 → 评审 → 研究者裁决 → 冻结。所有产出只追加，历史版本保留。"""
from __future__ import annotations

import json
import os
import threading
from concurrent.futures import ThreadPoolExecutor
from typing import Any

from core.common import REPO_ROOT, file_sha256, now_iso, write_jsonl
from social_v3 import render, review
from social_v3.api import Gateway
from social_v3.generation_request import GeneratorEnvelope, V3Config, build_request, build_revision_request, generation_controls, load_demos
from social_v3.pool import read_csv, write_csv
from social_v3.settings import Run, StageError, append, digest, rows

MAX_REVISIONS = 2
QUEUE_COLUMNS = (
    "fact_id", "ending", "version", "generator_status", "code_errors", "code_warnings", "provisional", "concerns", "missing", "notes",
    "risk_notes", "family_version", "decision", "reason", "reviewer", "knower_cue_control_feasible", "same_knower_as_s1", "exploration_feasible",
    "extra_world_aliases", "extra_alternative_aliases",
)
HUMAN = QUEUE_COLUMNS[QUEUE_COLUMNS.index("decision"):]


# ------------------------------------------------------------------ 造题
def latest(run: Run) -> dict[str, dict]:
    """每条知识最新一次成功解析的生成结果。"""
    return {r["fact_id"]: r for r in rows(run.generations) if r["output"]}


def _record(cfg: V3Config, run: Run, fact: dict, body: dict, result: dict, revision: int,
            issues: list[str] | None = None) -> dict:
    output = None
    if result["status"] == "valid":
        try:
            output = GeneratorEnvelope.model_validate(json.loads(result["content"])).model_dump()["result"]
        except ValueError:
            pass
    row = {"fact_id": fact["fact_id"], "revision": revision, "request_hash": digest(body), "output": output,
           "prompt": cfg.prompt.name, "controls": generation_controls(cfg, fact["fact_id"]),
           "revision_feedback": issues, "response": result}
    append(run.generations, row)
    return row


def blocked(run: Run, fact_id: str) -> str | None:
    """这条知识为什么不能生成：holds.jsonl 里最后一条是 hold，或上次生成失败且还没有解除记录。"""
    events = [r for r in rows(run.holds) if r["fact_id"] == fact_id]
    if events:
        return f"已暂停（{events[-1]['reason']}）" if events[-1]["action"] == "hold" else None
    mine = [r for r in rows(run.generations) if r["fact_id"] == fact_id]
    return "上次生成失败，尚未解除暂停" if mine and not mine[-1]["output"] else None


def set_hold(run: Run, fact_id: str, action: str, reason: str) -> None:
    """action: hold / release。只追加。"""
    if action not in ("hold", "release") or not reason.strip():
        raise StageError("暂停或解除都需要写明原因")
    if fact_id not in {r["fact_id"] for r in rows(run.locked)}:
        raise StageError(f"{fact_id} 不在锁定名单里")
    append(run.holds, {"fact_id": fact_id, "action": action, "reason": reason})


def generation_queue(cfg: V3Config, run: Run, fact_ids: list[str]) -> list[tuple[dict, dict]]:
    """恰好按给定 ID 组装请求。任何一条不合格就整批拒绝，一条也不发送。"""
    if not fact_ids:
        raise StageError("请用 --facts 逐个写出要生成的 fact_id")
    if len(set(fact_ids)) != len(fact_ids):
        raise StageError(f"fact_id 重复：{fact_ids}")
    locked = {f["fact_id"]: f for f in rows(run.locked)}
    done = latest(run)
    problems = []
    for fid in fact_ids:
        why = "未锁定" if fid not in locked else "已有生成结果（改动请用 revise）" if fid in done else blocked(run, fid)
        if why:
            problems.append(f"{fid}: {why}")
    if problems:
        raise StageError("整批未发送。" + "；".join(problems))
    queue = []
    for fid in fact_ids:
        body = build_request(cfg, fid)
        sent = json.loads(body["input"][-1]["content"])
        sent.pop("generation_controls", None)
        if sent != locked[fid]["inputs"]:
            raise StageError(f"{fid}: 当前输入与锁定时不同")
        queue.append((locked[fid], body))
    return queue


def generate(cfg: V3Config, run: Run, gateway: Gateway, fact_ids: list[str]) -> list[tuple[str, str]]:
    results = []
    for fact, body in generation_queue(cfg, run, fact_ids):
        row = _record(cfg, run, fact, body, gateway.responses(body), 0)
        if not row["output"]:      # 失败即暂停，之后必须显式解除才能重发
            set_hold(run, fact["fact_id"], "hold", f"生成失败：{row['response']['status']}")
        results.append((fact["fact_id"], row["output"]["status"] if row["output"] else row["response"]["status"]))
    return results


def revise(cfg: V3Config, run: Run, gateway: Gateway, fact_id: str, issues: list[str]) -> str:
    current = latest(run).get(fact_id)
    fact = {f["fact_id"]: f for f in rows(run.locked)}.get(fact_id)
    if not current or not fact:
        raise StageError(f"{fact_id} 还没有可修订的生成结果")
    if current["revision"] >= MAX_REVISIONS:
        raise StageError(f"{fact_id} 已修订 {MAX_REVISIONS} 轮，建议标 reserve")
    body = build_revision_request(cfg, fact_id, current["output"], issues)
    sent = json.loads(body["input"][-3]["content"])          # 末两条是上一版输出和修订意见
    sent.pop("generation_controls", None)
    if sent != fact["inputs"]:
        raise StageError(f"{fact_id}: 当前输入与锁定时不同")
    row = _record(cfg, run, fact, body, gateway.responses(body), current["revision"] + 1, issues)
    return row["output"]["status"] if row["output"] else row["response"]["status"]


# ------------------------------------------------------------------ 渲染与检查
def candidates(run: Run) -> list[tuple[dict, dict, dict]]:
    """(锁定知识, 输出, 生成记录)。"""
    facts = {f["fact_id"]: f for f in rows(run.locked)}
    return [(facts[fid], g["output"], g) for fid, g in latest(run).items() if g["output"]["status"] == "candidate"]


def code_check(fact: dict, out: dict) -> list[render.Issue]:
    aliases = fact["aliases"]["world"] + fact["aliases"]["alternative"]
    return render.check_family(fact["inputs"], out, aliases)


def version_of(fact: dict, out: dict, ending: str) -> str:
    """该结尾全部版本和问题的哈希：内容不变则研究者裁决可以保留。"""
    keep = ("S2", "probe") if ending == "S2" else (ending,)
    return digest([[r["story"], r["question"], r["gold"]] for r in render.render_family(fact["inputs"], out) if r["ending"] in keep])


def has_errors(fact: dict, out: dict) -> bool:
    return any(i.level == "error" for i in code_check(fact, out))


def render_all(run: Run) -> list[dict]:
    summary = []
    for fact, out, gen in candidates(run):
        issues = code_check(fact, out)
        fid = fact["fact_id"]
        name = f"{fid}_rev{gen['revision']}" if gen["revision"] else fid     # 修订版另存，首版文件保留
        errors = [i for i in issues if i.level == "error"]
        lines = [f"# {fid}", "", f"setting（元数据，不给被测模型）：{out['setting']}", ""]
        lines += [f"- {i.level} {i.code} @ {i.where}: {i.detail}" for i in issues] + [""]
        if not errors:
            table = render.render_family(fact["inputs"], out)
            write_jsonl(run.dir / "rendered" / f"{name}.jsonl", table)
            seen = None
            for r in table:
                vid = (r["ending"], r["alignment"], r["explicitness"], r["cue"])
                if vid != seen:
                    seen = vid
                    lines += ["", "## " + " · ".join(x for x in vid if x), "", r["story"] or "（无故事）", ""]
                lines.append(f"- **{r['question_id']}** {r['question']} → {r['gold']}")
        run.readable.mkdir(parents=True, exist_ok=True)
        (run.readable / f"{name}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
        summary.append({"fact_id": fid, "errors": len(errors), "warnings": len(issues) - len(errors)})
    return summary


# ------------------------------------------------------------------ 评审与裁决
def unfinished_revisions(run: Run) -> set[str]:
    """最近一次生成/修订没有成功解析的知识：latest() 仍是旧版，不能当作修订后的版本送审。"""
    last = {r["fact_id"]: r for r in rows(run.generations)}
    return {fid for fid, r in last.items() if not r["output"]}


def review_all(run: Run, gateway: Gateway, sealed_rubric, hold: tuple[str, ...] = (),
               only: tuple[str, ...] = ()) -> list[str]:
    """每位 judge 一个线程（同一位 judge 同时最多一个请求）；请求内容与串行时相同。"""
    log, todo, failed = [], [], unfinished_revisions(run)
    unknown = set(only) - {f["fact_id"] for f, _, _ in candidates(run)}
    if unknown:
        raise StageError(f"没有可评审的生成结果：{sorted(unknown)}")
    for fact, out, gen in candidates(run):
        if only and fact["fact_id"] not in only:
            continue
        if fact["fact_id"] in failed or fact["fact_id"] in hold:
            why = "最近一次修订未成功" if fact["fact_id"] in failed else "研究流程暂停"
            log.append(f"{fact['fact_id']}: {why}，跳过评审")
        elif has_errors(fact, out):
            log.append(f"{fact['fact_id']}: 代码检查未通过，跳过评审")
        else:
            todo.append((f"{fact['fact_id']}@{digest(out)}", fact, out))
    stop = threading.Event()       # 一个线程出错（如预算用尽），其余线程不再开始新的题族

    def one_judge(judge: dict) -> list[str]:
        done = []
        for label, fact, out in todo:
            if stop.is_set():
                break
            try:
                status = review.run_review(gateway, sealed_rubric, judge, fact["inputs"], out, label)
            except BaseException:
                stop.set()
                raise
            done.append(f"{label} {judge['id']}: {status}")
        return done

    with ThreadPoolExecutor(max_workers=len(run.s["judges"])) as pool:
        futures = [pool.submit(one_judge, judge) for judge in run.s["judges"]]
        for future in futures:
            log += future.result()
    return log


def export_review(run: Run) -> int:
    """生成 review_queue.csv。裁决只在题族没有出新版本且该结尾内容未变时保留；旧裁决另存 decision_history.jsonl。"""
    old = {(r["fact_id"], r["ending"], r["version"]): r for r in read_csv(run.queue)} if run.queue.exists() else {}
    _archive_decisions(run, list(old.values()))
    review_rows = rows(run.reviews)
    frozen = run.calibration / "rubric_frozen.md"      # 只归并当前评分标准版本下的评审
    rubric_version = review.rubric_hash(frozen if frozen.exists() else REPO_ROOT / run.s["rubric"])
    judges = [j["id"] for j in run.s["judges"]]
    table = []
    facts = {f["fact_id"]: f for f in rows(run.locked)}
    for fid, gen in latest(run).items():
        fact, out = facts[fid], gen["output"]
        if out["status"] != "candidate":
            table.append({"fact_id": fid, "ending": "all", "version": digest(out), "generator_status": out["status"],
                          "concerns": f"{out['affected_module']}: {out['reason']}"})
            continue
        issues = code_check(fact, out)
        errors = "; ".join(f"{i.code}@{i.where}" for i in issues if i.level == "error")
        warnings = "; ".join(f"{i.code}@{i.where}: {i.detail}" for i in issues if i.level == "warning")
        summary = review.summarize(review_rows, f"{fid}@{digest(out)}", judges, rubric_version)
        for ending in ("S0", "S1", "S2"):
            version = "" if errors else version_of(fact, out, ending)
            table.append({"fact_id": fid, "ending": ending, "version": version, "generator_status": "candidate",
                          "code_errors": errors, "code_warnings": warnings, "risk_notes": "; ".join(out["risk_notes"]),
                          "family_version": digest(out), **summary[ending]})
    for row in table:
        previous = old.get((row["fact_id"], row["ending"], row["version"]), {})
        if previous.get("family_version") and previous["family_version"] != row.get("family_version"):
            previous = {}          # 新版本须重新裁决，即使这个结尾的文字没变
        row.update({k: previous.get(k, "") for k in HUMAN})
    write_csv(run.queue, QUEUE_COLUMNS, table)
    return len(table)


def _archive_decisions(run: Run, queue_rows: list[dict]) -> None:
    keys = ("fact_id", "ending", "version", "decision", "reason", "reviewer")
    seen = {tuple(r.get(k, "") for k in keys) for r in rows(run.decision_history)}
    for r in queue_rows:
        if r.get("decision") and tuple(r.get(k, "") for k in keys) not in seen:
            append(run.decision_history, {k: r.get(k, "") for k in (*keys, "family_version", *HUMAN)})


def _yes(value: str) -> bool:
    return value.strip().lower() in ("y", "yes", "true", "1")


def qualified(run: Run) -> tuple[list[dict], list[str], dict[str, str]]:
    """返回 (合格题族, 尚未裁决的项, 未入选原因)。"""
    if not run.queue.exists():
        raise StageError("先运行 export-review 并填写裁决")
    decisions = {(r["fact_id"], r["ending"]): r for r in read_csv(run.queue)}
    passed, pending, excluded = [], [], {}
    for fact, out, gen in candidates(run):
        fid = fact["fact_id"]
        if has_errors(fact, out):
            excluded[fid] = "代码检查未通过"
            continue
        endings = []
        for ending in ("S0", "S1", "S2"):
            row = decisions.get((fid, ending))
            if not row or row["version"] != version_of(fact, out, ending) or not row["decision"].strip():
                pending.append(f"{fid}/{ending}")
            elif row["decision"].strip() not in ("pass", "revise", "reserve"):
                raise StageError(f"{fid}/{ending}: decision 只能是 pass/revise/reserve")
            else:
                if not row["reviewer"].strip():
                    raise StageError(f"{fid}/{ending}: 裁决需要填写 reviewer")
                endings.append(row)
        if len(endings) < 3:
            continue
        if any(r["decision"].strip() != "pass" for r in endings):
            excluded[fid] = "研究者裁决未全部通过"
        elif not all(_yes(r[k]) for r in endings[1:] for k in ("knower_cue_control_feasible", "same_knower_as_s1")):
            excluded[fid] = "知情者对照条件不成立"
        else:
            aliases = {k: list(v) for k, v in fact["aliases"].items()}
            for r in endings:
                for k in aliases:
                    aliases[k] += [a.strip() for a in r[f"extra_{k}_aliases"].split(";") if a.strip()]
            passed.append({"fact": fact, "output": out, "generation": gen, "aliases": aliases,
                           "probe": _yes(endings[2]["exploration_feasible"])})
    return passed, pending, excluded


def request_message(story: str | None, question: str, instruction: str) -> list[dict[str, str]]:
    parts = [p for p in (story, question, instruction) if p]
    return [{"role": "user", "content": "\n\n".join(parts)}]


def freeze(cfg: V3Config, run: Run) -> dict[str, Any]:
    if (run.frozen / "manifest.json").exists():
        raise StageError("已经冻结过。冻结后发现缺陷请记录勘误，不要重做冻结")
    passed, pending, excluded = qualified(run)
    if pending:
        raise StageError(f"还有 {len(pending)} 项未裁决，不能冻结：{pending[:8]}")
    if not passed:
        raise StageError("没有合格题族")
    ids = [p["fact"]["fact_id"] for p in passed]
    if len(set(ids)) != len(ids) or set(ids) & set(run.s["development_facts"]):
        raise StageError("冻结名单里有重复或开发题")
    requests, answers = [], []
    for p in sorted(passed, key=lambda p: p["fact"]["priority"]):
        for r in render.render_family(p["fact"]["inputs"], p["output"], include_probe=p["probe"]):
            messages = request_message(r["story"], r["question"], run.s["answer_instruction"])
            meta = {k: r[k] for k in ("fact_id", "ending", "alignment", "explicitness", "cue", "question_id")}
            rid = digest([meta, messages])
            requests.append({"request_id": rid, "messages": messages})
            answers.append({"request_id": rid, **meta, "gold": r["gold"], "aliases": p["aliases"],
                            "world_value": p["fact"]["inputs"]["world_value"],
                            "alternative_value": p["fact"]["inputs"]["alternative_value"]})
    write_jsonl(run.frozen / "requests.jsonl", requests)
    write_jsonl(run.frozen / "answers.jsonl", answers)
    write_jsonl(run.frozen / "families.jsonl", [{"fact": p["fact"], "output": p["output"], "probe": p["probe"]} for p in passed])
    manifest = {"frozen_at": now_iso(), "n_families": len(passed), "fact_ids": sorted(ids), "n_requests": len(requests),
                "excluded": excluded, "code_commit": _commit(),
                "hashes": {n: file_sha256(run.frozen / n) for n in ("requests.jsonl", "answers.jsonl", "families.jsonl")},
                "inputs": {"config_and_prompt": [file_sha256(cfg.prompt), digest(run.s)],
                           "candidates": file_sha256(cfg.candidates), "samples": file_sha256(cfg.samples),
                           "demo_order": [d["setting"] for _, d in load_demos(cfg)]}}
    (run.frozen / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    for f in run.frozen.iterdir():
        os.chmod(f, 0o444)
    return manifest


def _commit() -> str | None:
    import subprocess
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, capture_output=True, text=True, timeout=10).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return None
