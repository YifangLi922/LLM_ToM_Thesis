"""输入检查、研究者初筛表、锁定事实。"""
from __future__ import annotations

import csv
import re
from collections import Counter
from pathlib import Path

from core.common import REPO_ROOT, read_jsonl
from social_v3.generation_request import INPUT_FIELDS, V3Config, load_demos, target_inputs
from social_v3.settings import Run, StageError, append, digest, rows

SCREEN_COLUMNS = (
    "fact_id", "priority", "tier", "domain", "subcategory", "relation", "world_value", "alternative_value", "template_id",
    "source_url", "markdown_notes", "s0_idea", "s1_accommodation_idea", "s1_independent_idea", "s2_ideas",
    "why_agent_accepts", "cue_experience_idea", "cue_source_idea", "risks", "screening_decision", "reason",
)
DECISIONS = ("", "ready", "repair", "reserve")


def read_csv(path: Path) -> list[dict[str, str]]:
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, columns, table: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=columns, extrasaction="ignore")
        w.writeheader()
        w.writerows(table)


def inspect(cfg: V3Config, run: Run) -> list[str]:
    pool = read_jsonl(cfg.candidates)
    problems = []
    if len({r["fact_id"] for r in pool}) != len(pool):
        problems.append("fact_id 重复")
    for r in pool:
        missing = [k for k in INPUT_FIELDS if k not in ("agent_name", "knower_name", "b_subject", "a_object") and not r.get(k)]
        if missing:
            problems.append(f"{r['fact_id']} 缺字段 {missing}")
    tiers = Counter(r["tier"] for r in pool)
    first25 = {r["subcategory_id"] for r in sorted(pool, key=lambda r: r["priority"])[:25]}
    per_sub = Counter(r["subcategory_id"] for r in pool)
    load_demos(cfg)
    unpriced = [m for m, p in run.s["prices"].items() if not p]
    return [
        f"候选知识 {len(pool)} 条（首选 {tiers['main']}，候补 {tiers['reserve']}）",
        f"小类 {len(per_sub)} 个，每类条数 {sorted(set(per_sub.values()))}，前 25 条覆盖 {len(first25)} 个小类",
        f"示范 {list(cfg.demos)}；开发题 {run.s['development_facts']}",
        f"价格未知（真实调用前必须填写）：{unpriced or '无'}",
        "问题：" + ("无" if not problems else "；".join(problems)),
    ]


def _markdown_notes(path: Path) -> dict[str, str]:
    """研究者的故事构思只为初筛表读取；造题请求的组装代码从不读取本文件。"""
    notes = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"- \*\*(.+?)\*\*\s*(.+)", line)
        if m and "S1" in m.group(2):
            notes[m.group(1)] = m.group(2)
    return notes


def screen(cfg: V3Config, run: Run) -> Path:
    if run.screening.exists():
        raise StageError(f"{run.screening} 已存在（里面可能有你的决定），不覆盖")
    notes = _markdown_notes(REPO_ROOT / run.s["screening_notes"])
    table = [{**r, "domain": r["domain_id"], "subcategory": r["subcategory_id"], "relation": r["knowledge_relation"],
              "source_url": r["source_urls"][0], "markdown_notes": notes.get(r["topic_zh"], "")}
             for r in sorted(read_jsonl(cfg.candidates), key=lambda r: r["priority"])]
    write_csv(run.screening, SCREEN_COLUMNS, table)
    return run.screening


def lock(cfg: V3Config, run: Run) -> tuple[list[str], int]:
    """screening_decision=ready 的知识写入 locked_facts.jsonl（只追加；已锁定且内容变化会拒绝）。"""
    if not run.screening.exists():
        raise StageError("先运行 screen 生成初筛表，再填写 screening_decision")
    decided = read_csv(run.screening)
    bad = [r["fact_id"] for r in decided if r["screening_decision"].strip() not in DECISIONS]
    if bad:
        raise StageError(f"screening_decision 只能是 ready/repair/reserve：{bad}")
    locked = {r["fact_id"]: r for r in rows(run.locked)}
    records = {r["fact_id"]: r for r in read_jsonl(cfg.candidates)}
    added = []
    for row in decided:
        fid = row["fact_id"]
        if row["screening_decision"].strip() != "ready":
            continue
        if fid in run.s["development_facts"]:
            raise StageError(f"{fid} 是开发题，不能进入正式题集")
        inputs, record = target_inputs(cfg, fid), records[fid]
        aliases = {"world": record["world_aliases"], "alternative": record["alternative_aliases"]}
        answers = {a.lower() for v in aliases.values() for a in v}
        if answers & {inputs["agent_name"].lower(), inputs["knower_name"].lower()}:
            raise StageError(f"{fid}: 分配的姓名与答案重名")
        entry = {"fact_id": fid, "priority": record["priority"], "inputs": inputs, "aliases": aliases,
                 "record_hash": digest(record)}
        if fid in locked:
            if locked[fid]["record_hash"] != entry["record_hash"]:
                raise StageError(f"{fid} 锁定后知识记录被改过：请换新的 --run，或撤销改动")
            continue
        append(run.locked, entry)
        added.append(fid)
    return added, len(rows(run.locked))
