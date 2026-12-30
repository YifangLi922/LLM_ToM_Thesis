"""judge 校准：研究者确认过的开发样例作正例，每个反例只改一处。judge 不知道哪条改过。"""
from __future__ import annotations

import copy
import json
import shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from core.common import REPO_ROOT, file_sha256, read_jsonl
from social_v3 import review
from social_v3.api import Gateway
from social_v3.generation_request import V3Config
from social_v3.pool import write_csv
from social_v3.settings import Run, StageError, digest, rows

# (编号, 样例, 期望结尾, 期望标准, 字段路径, 原文, 改成)
EDITS = [
    ("N1", "K30", "S1", ("C4", "C7"), ("s1", "ending"), "her start date in Osaka is now fixed in her contract",
     "HR will decide whether to accept her preferred month"),
    ("N2", "K28", "S1", ("C5",), ("s1", "ending"), "has received one of the invitations",
     "has received one of the invitations and has read the union's planning handbook"),
    ("N3", "DEV_MERCURY", "S2", ("C6", "C10"), ("s2", "message"), "the planet closest to the Sun", "Venus"),
    ("N4", "K15", "S2", ("C6", "C7"), ("s2", "message"), "I'll make the label for it.",
     "I'll make the label once I have seen the cylinder you bring."),
    ("N5", "DEV_MERCURY", "S2", ("C11",), ("s2", "setup"), "Alex and Robin are each doing the scavenger hunt on their own.",
     "Alex and Robin, the museum's astronomy lecturer, are each doing the scavenger hunt on their own."),
]


def cases(cfg: V3Config, confirmed: list[str]) -> list[dict]:
    samples = {r["inputs"]["fact_id"]: r for r in read_jsonl(cfg.samples)}
    unknown = [f for f in confirmed if f not in samples]
    if not confirmed or unknown:
        raise StageError(f"--confirmed-positives 须列出你亲自确认过的样例 ID（{sorted(samples)}）")
    out = [{"case": f"P_{f}", "inputs": samples[f]["inputs"], "output": samples[f]["output"], "ending": None, "expect": ()}
           for f in confirmed]
    for case, fact, ending, expect, (part, field), old, new in EDITS:
        if fact not in confirmed:
            continue
        output = copy.deepcopy(samples[fact]["output"])
        if output[part][field].count(old) != 1:
            raise StageError(f"{case}: 样例原文已变化，请先核对校准改动")
        output[part][field] = output[part][field].replace(old, new)
        out.append({"case": case, "inputs": samples[fact]["inputs"], "output": output, "ending": ending, "expect": expect})
    return out


def planned(run: Run, rubric: Path, todo: list[dict]) -> list[str]:
    """本轮要用到的请求哈希（不发送）。"""
    return [digest(review.judge_body(j, rubric, p)) for c in todo for j in run.s["judges"]
            for p in review.plan_payloads(j, c["inputs"], c["output"])]


def calibrate(cfg: V3Config, run: Run, gateway: Gateway, confirmed: list[str]) -> Path:
    """每一轮写到 calibration/<rubric版本>-<请求指纹>/，旧轮次保留供对比。"""
    rubric = REPO_ROOT / run.s["rubric"]
    version = review.rubric_hash(rubric)
    todo = cases(cfg, confirmed)
    round_id = f"{version}-{digest(sorted(planned(run, rubric, todo)))[:8]}"
    folder = run.calibration / round_id
    ratings_log: list[dict] = []

    def one(job):
        c, judge = job
        label = f"{c['inputs']['fact_id']}@{digest(c['output'])}"
        used: list[dict] = []
        status = review.run_review(gateway, rubric, judge, c["inputs"], c["output"], label, used)
        ratings_log.extend({"case": c["case"], "judge": judge["id"], "phase": r["phase"], **x}
                           for r in used for x in r["ratings"] or [])
        flagged = list(dict.fromkeys((x["ending"], x["criterion"], x["issue"]) for r in used
                                     for x in r["ratings"] or [] if review.concerning(x)))
        hits = [f for f in flagged if f[0] == c["ending"] and f[1] in c["expect"]]
        outcome = "incomplete" if status != "ok" else (("false_reject" if flagged else "ok") if not c["expect"]
                                                       else ("detected" if hits else "missed"))
        return {"case": c["case"], "judge": judge["id"], "status": status, "expected": " ".join(c["expect"]),
                "outcome": outcome, "flags": " || ".join(f"{e} {k}: {why}" for e, k, why in flagged)}

    table = []
    with ThreadPoolExecutor(max_workers=run.s["workers"] * 2) as ex:
        for positives in (True, False):          # 先跑正例：反例里没改动的部分直接复用缓存
            jobs = [(c, j) for c in todo if (not c["expect"]) == positives for j in run.s["judges"]]
            table += list(ex.map(one, jobs))
    path = folder / "calibration.csv"
    write_csv(path, ("case", "judge", "status", "expected", "outcome", "flags"), table)
    (folder / "ratings.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in ratings_log),
                                          encoding="utf-8")
    (folder / "meta.json").write_text(json.dumps(
        {"round_id": round_id, "rubric_hash": version, "confirmed": confirmed,
         "complete": all(r["outcome"] != "incomplete" for r in table)}), encoding="utf-8")
    return path


def seal(run: Run) -> Path:
    """研究者看过校准结果后封存当前 rubric。正式评审只用封存版。"""
    rubric = REPO_ROOT / run.s["rubric"]
    version = review.rubric_hash(rubric)
    metas = [json.loads(p.read_text(encoding="utf-8")) for p in run.calibration.glob("*/meta.json")]
    if not any(m["rubric_hash"] == version and m["complete"] for m in metas):
        raise StageError("当前版本的 rubric 还没有一轮完整的校准：先运行 calibrate 并查看结果")
    target = run.calibration / "rubric_frozen.md"
    shutil.copyfile(rubric, target)
    (run.calibration / "seal.json").write_text(json.dumps({"sha256": file_sha256(target)}), encoding="utf-8")
    return target


def sealed_rubric(run: Run) -> Path:
    target, record = run.calibration / "rubric_frozen.md", run.calibration / "seal.json"
    if not record.exists() or json.loads(record.read_text(encoding="utf-8"))["sha256"] != file_sha256(target):
        raise StageError("还没有封存的 rubric：先 calibrate，看过结果后运行 seal-rubric")
    return target
