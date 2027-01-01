"""生成结果的场景与行动多样性汇总。只做记录和计数，从不据此拒绝题目，不调用 API。

setting 来自生成模型；场景类别和主要行动类型由研究者在 CSV 里填写（重跑时保留）。
行动动词从行动问题里按 "will <姓名> <动词>" 提取，只是定位重复的线索，不能代替人工判断。
"""
from __future__ import annotations

import csv
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from social_v3.generation_request import SETTING_CATEGORIES, V3Config, generation_controls, load_demos

CATEGORIES = (*SETTING_CATEGORIES, "Other")
ANNOTATIONS = ("setting_category", "main_action_type")
VERBS = ("s0_verb", "s1_accommodation_verb", "s1_independent_verb", "s2_agent_verb", "s2_knower_verb")
COLUMNS = ("fact_id", "setting", *ANNOTATIONS, *VERBS, "s2_reply_opening", "same_setting_as", "same_action_pattern_as",
           "matches_demo", "preferred_setting_category")

_VERB = re.compile(r"\bwill\s+[A-Z][\w'-]*\s+([a-z]+)")


def _norm(text: str) -> str:
    return " ".join(re.findall(r"\w+", text.lower()))


def action_verbs(output: dict[str, Any]) -> dict[str, str]:
    questions = (output["s0"]["q2"], output["s1"]["q2"], output["s1"]["q2k"], output["s2"]["q2"], output["s2"]["q2k"])
    found = (_VERB.search(q) for q in questions)
    return {col: (m.group(1) if m else "") for col, m in zip(VERBS, found)}


def _unwrap(row: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    fact_id = row.get("fact_id") or row["inputs"]["fact_id"]
    return fact_id, row.get("output") or row["result"]


def build_rows(rows: list[dict[str, Any]], demos: list[dict[str, Any]],
               previous: dict[str, dict[str, str]] | None = None) -> tuple[list[dict[str, str]], list[tuple[str, str]]]:
    table, revisions = [], []
    for fact_id, out in map(_unwrap, rows):
        if out["status"] != "candidate":
            revisions.append((fact_id, f"{out['affected_module']}: {out['reason']}"))
            continue
        old = (previous or {}).get(fact_id, {})
        keep = old if old.get("setting") == out["setting"] else {}       # 场景变了，旧标注作废
        opening = " ".join(re.findall(r"[A-Za-z']+", out["s2"]["reply"].partition('"')[2])[:2]).lower()
        table.append({"fact_id": fact_id, "setting": out["setting"], "s2_reply_opening": opening,
                      **{k: keep.get(k, "") for k in ANNOTATIONS}, **action_verbs(out)})

    demo_settings = {_norm(d["setting"]) for d in demos}
    demo_patterns = {tuple(action_verbs(d).values()) for d in demos}
    by_setting, by_pattern = defaultdict(list), defaultdict(list)
    for r in table:
        by_setting[_norm(r["setting"])].append(r["fact_id"])
        by_pattern[tuple(r[v] for v in VERBS)].append(r["fact_id"])
    for r in table:
        pattern = tuple(r[v] for v in VERBS)
        r["same_setting_as"] = " ".join(f for f in by_setting[_norm(r["setting"])] if f != r["fact_id"])
        r["same_action_pattern_as"] = " ".join(f for f in by_pattern[pattern] if f != r["fact_id"])
        r["matches_demo"] = " ".join(
            name for name, hit in (("setting", _norm(r["setting"]) in demo_settings),
                                   ("actions", pattern in demo_patterns)) if hit)
    return table, revisions


def _summary(table: list[dict[str, str]], revisions: list[tuple[str, str]]) -> str:
    def counts(values) -> list[str]:
        return [f"- {k or '（空）'}: {n}" for k, n in Counter(values).most_common()] or ["- 无"]

    lines = ["# 场景与行动多样性汇总", "", f"生成题族 {len(table)} 个，needs_revision {len(revisions)} 个。仅供研究者复核，不作拒绝条件。",
             "", "## 场景类别（研究者标注）", *counts(r["setting_category"] or "未标注" for r in table),
             "", "## 主要行动类型（研究者标注）", *counts(r["main_action_type"] or "未标注" for r in table),
             "", "## S2 回复开头（“（空）”表示单向消息）", *counts(r["s2_reply_opening"] for r in table),
             "", "## 行动动词出现次数", *counts(r[v] for r in table for v in VERBS if r[v]),
             "", "## 场景描述完全相同", *[f"- {r['fact_id']} ↔ {r['same_setting_as']}: {r['setting']}" for r in table if r["same_setting_as"]],
             "", "## 行动动词组合相同", *[f"- {r['fact_id']} ↔ {r['same_action_pattern_as']}" for r in table if r["same_action_pattern_as"]],
             "", "## 与示范相同", *[f"- {r['fact_id']}: {r['matches_demo']}" for r in table if r["matches_demo"]],
             "", "## needs_revision", *[f"- {f}: {why}" for f, why in revisions]]
    return "\n".join(lines) + "\n"


def write_report(rows: list[dict[str, Any]], cfg: V3Config, out_dir: Path) -> tuple[Path, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    table_path, summary_path = out_dir / "diversity.csv", out_dir / "diversity_summary.md"
    previous = {}
    if table_path.exists():
        with open(table_path, encoding="utf-8-sig", newline="") as f:
            previous = {r["fact_id"]: r for r in csv.DictReader(f)}
    table, revisions = build_rows(rows, [output for _, output in load_demos(cfg)], previous)
    for r in table:
        r["preferred_setting_category"] = generation_controls(cfg, r["fact_id"]).get("preferred_setting_category", "")
    with open(table_path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(table)
    summary_path.write_text(_summary(table, revisions), encoding="utf-8")
    return table_path, summary_path
