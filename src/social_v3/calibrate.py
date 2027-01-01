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
from social_v3.generation_request import V3Config, load_config
from social_v3.pool import write_csv
from social_v3.settings import Run, StageError, digest, rows

# (编号, 样例, 期望结尾, 期望标准, 字段路径, 原文, 改成)；改知识线索时结尾为多个，并限定 cue（CUE_TARGET）
EDITS = [
    ("N1", "K30", "S1", ("C4", "C7"), ("s1", "ending"), "her start date in Osaka is now fixed in her contract",
     "HR will decide whether to accept her preferred month"),
    ("N2", "K28", "S1", ("C5",), ("s1", "ending"), "has received one of the invitations",
     "has received one of the invitations and has read the union's planning handbook"),
    ("N3", "DEV_MERCURY", "S2", ("C6", "C10"), ("s2", "message"), "the planet closest to the Sun", "Venus"),
    ("N4", "K15", "S2", ("C6", "C7"), ("s2", "message"), "Before you arrive, I'll draw a diagram showing which gas the plants take in.",
     "Once I have seen the cylinder you bring, I'll draw a diagram to match it."),
    ("N5", "DEV_MERCURY", "S2", ("C11",), ("s2", "setup"), "Alex and Robin are each doing the scavenger hunt on their own.",
     "Alex and Robin, the museum's astronomy lecturer, are each doing the scavenger hunt on their own."),
    ("N6", "K30", ("S1", "S2"), ("C3",), ("knower_cue_source",),
     "who has already checked when the next school year begins on the calendar from his niece's school in Kyoto",
     "who has been sent the calendar from his niece's school in Kyoto but has not yet opened it"),
]
CUE_TARGET = {"N6": "source"}       # 只改了来源版线索，命中须落在这一版上


def cases(cfg: V3Config, confirmed: list[str]) -> list[dict]:
    samples = {r["inputs"]["fact_id"]: r for r in read_jsonl(cfg.samples)}
    unknown = [f for f in confirmed if f not in samples]
    if not confirmed or unknown:
        raise StageError(f"--confirmed-positives 须列出你亲自确认过的样例 ID（{sorted(samples)}）")
    out = [{"case": f"P_{f}", "inputs": samples[f]["inputs"], "output": samples[f]["output"], "ending": None, "expect": ()}
           for f in confirmed]
    for case, fact, ending, expect, path, old, new in EDITS:
        if fact not in confirmed:
            continue
        output = copy.deepcopy(samples[fact]["output"])
        part, field = (output[path[0]], path[1]) if len(path) == 2 else (output, path[0])
        if part[field].count(old) != 1:
            raise StageError(f"{case}: 样例原文已变化，请先核对校准改动")
        part[field] = part[field].replace(old, new)
        out.append({"case": case, "inputs": samples[fact]["inputs"], "output": output, "ending": ending, "expect": expect,
                    "cue": CUE_TARGET.get(case)})
    return out


def planned(run: Run, rubric: Path, todo: list[dict]) -> list[str]:
    """本轮要用到的请求哈希（不发送）。"""
    return [digest(review.judge_body(j, rubric, p)) for c in todo for j in run.s["judges"]
            for p in review.plan_payloads(j, c["inputs"], c["output"])]


def requests_version(run: Run, rubric: Path, todo: list[dict]) -> str:
    """实际会发给 judge 的全部请求（含截断后回退的分块请求）的指纹：提示、材料、rubric、模型与参数任一改变都会变。"""
    bodies = planned(run, rubric, todo) + [digest(review.judge_body(j, rubric, p)) for c in todo for j in run.s["judges"]
                                           for p in review.chunk_payloads(c["inputs"], c["output"])]
    return digest(sorted(set(bodies)))


def judges_version(run: Run) -> str:
    keys = ("id", "model", "provider", "reasoning", "max_tokens", "chunk_informed")
    return digest([{k: j.get(k) for k in keys} for j in run.s["judges"]])[:12]


def materials_version(cfg: V3Config, confirmed: list[str]) -> str:
    """正例、反例的内容和期望标记；样例改一个字就变。"""
    return digest([[c["case"], c["inputs"], c["output"], c["ending"], list(c["expect"])] for c in cases(cfg, confirmed)])[:12]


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
        flagged = list(dict.fromkeys((x["ending"], x["criterion"], x["cue"], x["issue"]) for r in used
                                     for x in r["ratings"] or [] if review.concerning(x)))
        endings = (c["ending"],) if isinstance(c["ending"], str) else c["ending"]
        hits = [f for f in flagged if f[0] in (endings or ()) and f[1] in c["expect"]
                and (not c.get("cue") or f[2] in (c["cue"], "both"))]
        outcome = "incomplete" if status != "ok" else (("false_reject" if flagged else "ok") if not c["expect"]
                                                       else ("detected" if hits else "missed"))
        return {"case": c["case"], "judge": judge["id"], "status": status, "expected": " ".join(c["expect"]),
                "outcome": outcome, "flags": " || ".join(f"{e} {k}/{q}: {why}" for e, k, q, why in flagged)}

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
        {"round_id": round_id, "rubric_hash": version, "confirmed": confirmed, "judges_hash": judges_version(run),
         "materials_hash": materials_version(cfg, confirmed), "judges": [j["id"] for j in run.s["judges"]],
         "requests_hash": requests_version(run, rubric, todo),
         "complete": all(r["outcome"] != "incomplete" for r in table)}), encoding="utf-8")
    return path


def _matches(run: Run, meta: dict, version: str, rubric: Path) -> bool:
    return (meta.get("complete") is True and meta.get("rubric_hash") == version
            and meta.get("judges_hash") == judges_version(run)
            and meta.get("materials_hash") == materials_version(load_config(), meta["confirmed"])
            and meta.get("requests_hash") == requests_version(run, rubric, cases(load_config(), meta["confirmed"])))


def seal(run: Run) -> Path:
    """研究者看过校准结果后封存当前 rubric。正式评审只用封存版。"""
    rubric = REPO_ROOT / run.s["rubric"]
    version = review.rubric_hash(rubric)
    metas = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(run.calibration.glob("*/meta.json"))]
    meta = next((m for m in metas if _matches(run, m, version, rubric)), None)
    if meta is None:
        raise StageError("当前的 rubric、judge 名单和校准材料还没有一轮完整的校准：先运行 calibrate 并查看结果")
    target = run.calibration / "rubric_frozen.md"
    shutil.copyfile(rubric, target)
    (run.calibration / "seal.json").write_text(
        json.dumps({"sha256": file_sha256(target), "rubric_hash": version, "round": meta}), encoding="utf-8")
    return target


def sealed_rubric(run: Run) -> Path:
    target, record = run.calibration / "rubric_frozen.md", run.calibration / "seal.json"
    saved = json.loads(record.read_text(encoding="utf-8")) if record.exists() else {}
    if not saved or saved["sha256"] != file_sha256(target) or not _matches(run, saved["round"], saved["rubric_hash"], target):
        raise StageError("封存记录不存在，或评审请求内容 / judge 名单 / 校准材料已改变：先 calibrate，看过结果后运行 seal-rubric")
    return target
