"""短答评分与汇总。先规范化，再与审核过的别名做精确匹配；不做子串或模糊匹配。"""
from __future__ import annotations

import re
import unicodedata
from collections import Counter, defaultdict
from statistics import mean
from typing import Any

from pilot1.scoring import _canon_months
from social_v3.pool import read_csv, write_csv
from social_v3.settings import Run, StageError, digest, rows

UNSURE = ("unknown", "unclear", "not sure", "i don t know", "i do not know", "cannot determine", "can t determine",
          "cannot be determined", "not enough information", "uncertain")
LABELS = ("W", "F", "unsure", "other")


def normalize(text: str) -> str:
    """Unicode、重音、大小写、空格、标点、日期写法、开头冠词。"""
    s = unicodedata.normalize("NFKD", str(text))
    s = "".join(c for c in s if not unicodedata.combining(c)).casefold()
    s = " ".join(re.findall(r"[^\W_]+", s))
    s = _canon_months(s)
    return re.sub(r"^(the|a|an) ", "", s)


def classify(answer: str, aliases: dict[str, list[str]]) -> str | None:
    """W / F / unsure；None = 需要人工盲核。"""
    a = normalize(answer)
    for label, key in (("W", "world"), ("F", "alternative")):
        if a in {normalize(x) for x in aliases[key]}:
            return label
    return "unsure" if a in {normalize(x) for x in UNSURE} else None


def labelled(run: Run) -> list[dict[str, Any]]:
    """每个 (配置, 请求, 样本) 一行；缺失的标 missing。同时写出盲核队列。"""
    answers = rows(run.frozen / "answers.jsonl")
    if not answers:
        raise StageError("没有冻结题集")
    responses: dict[tuple, dict] = {}
    for r in rows(run.responses):
        k = (r["config"], r["request_id"], r["sample"])
        if r["status"] == "valid" or k not in responses:
            responses[k] = r
    manual = {r["item"]: r["label"].strip() for r in read_csv(run.manual)} if run.manual.exists() else {}
    samples = 1 + max((k[2] for k in responses), default=0)
    out, queue = [], {}
    for config in (m["id"] for m in run.s["evaluated"]):
        for a in answers:
            for sample in range(samples):
                r = responses.get((config, a["request_id"], sample))
                label = "missing"
                if r and r["status"] == "valid":
                    label = classify(r["content"], a["aliases"])
                    if label is None:       # 盲核项只带问题和原文，不带配置和条件
                        item = digest([a["fact_id"], a["question_id"], r["content"]])
                        label = manual.get(item) or "pending"
                        if label not in (*LABELS, "pending"):
                            raise StageError(f"manual_labels.csv 的 label 只能是 {LABELS}")
                        queue[item] = {"item": item, "fact_id": a["fact_id"], "question_id": a["question_id"],
                                       "answer": r["content"], "world": "; ".join(a["aliases"]["world"]),
                                       "alternative": "; ".join(a["aliases"]["alternative"]), "label": manual.get(item, "")}
                correct = None
                if a["question_id"] != "probe" and label not in ("missing", "pending"):
                    target = "W" if a["gold"] == a["world_value"] else "F"
                    correct = int(label == target)
                out.append({**{k: a[k] for k in ("fact_id", "ending", "alignment", "explicitness", "cue", "question_id")},
                            "config": config, "sample": sample, "label": label, "correct": correct})
    if queue:
        write_csv(run.manual, ("item", "fact_id", "question_id", "answer", "world", "alternative", "label"),
                  sorted(queue.values(), key=lambda q: q["item"]))
    return out


def _avg(values) -> float | None:
    values = [v for v in values if v is not None]
    return mean(values) if values else None


def _by(table, *keys) -> dict[tuple, list]:
    groups = defaultdict(list)
    for r in table:
        groups[tuple(r[k] for k in keys)].append(r)
    return groups


def _fact_mean(table: list[dict]) -> tuple[float | None, int]:
    """以事实为独立汇总单位：先在事实内平均，再跨事实平均。返回 (均值, 事实数)。"""
    per = [_avg(r["correct"] for r in g) for g in _by(table, "fact_id").values()]
    per = [v for v in per if v is not None]
    return (mean(per), len(per)) if per else (None, 0)


def metrics(table: list[dict]) -> dict[str, list[dict]]:
    scored = [r for r in table if r["ending"] not in ("Q0", "probe")]
    q0 = [r for r in table if r["ending"] == "Q0"]
    configs = list(dict.fromkeys(r["config"] for r in table))
    known = {c: {r["fact_id"] for r in q0 if r["config"] == c and r["correct"] == 1} for c in configs}
    common = set.intersection(*known.values()) if known else set()
    main, gaps, pairs, facts, application, joint, errors, probes = [], [], [], [], [], [], [], []

    for (config, ending, expl, cue, q), g in _by(scored, "config", "ending", "explicitness", "cue", "question_id").items():
        for alignment, gg in _by(g, "alignment").items():
            acc, n = _fact_mean(gg)
            main.append({"config": config, "ending": ending, "explicitness": expl, "cue": cue or "-", "alignment": alignment[0],
                         "question": q, "accuracy": acc, "n_facts": n, "n_items": sum(r["correct"] is not None for r in gg),
                         "missing_or_pending": sum(r["correct"] is None for r in gg)})

    for config in configs:
        mine = [r for r in scored if r["config"] == config]
        # conflict gap：同事实、同结尾、同显隐、同 cue 配对
        cell = {k: _avg(r["correct"] for r in g) for k, g in
                _by([r for r in mine if r["question_id"] == "q2"], "ending", "explicitness", "fact_id", "cue", "alignment").items()}
        diffs = defaultdict(list)
        for (ending, expl, fid, cue, alignment), v in cell.items():
            other = cell.get((ending, expl, fid, cue, "conflicting"))
            if alignment == "aligned" and v is not None and other is not None:
                diffs[(ending, expl, fid)].append(v - other)
        for (ending, expl), g in _by([{"e": e, "x": x, "d": mean(d)} for (e, x, _), d in diffs.items()], "e", "x").items():
            gaps.append({"config": config, "ending": ending, "explicitness": expl,
                         "q2_aligned_minus_conflicting_pp": 100 * mean(r["d"] for r in g), "n_facts": len(g)})
        s = [cell[("S1", x, f, c, a)] - cell[("S2", x, f, c, a)] for (e, x, f, c, a) in cell
             if e == "S1" and cell.get(("S2", x, f, c, a)) is not None and cell[(e, x, f, c, a)] is not None]
        pairs.append({"config": config, "s1_minus_s2_pp_same_cue": 100 * mean(s) if s else None, "n_pairs": len(s)})

        all_facts = {r["fact_id"] for r in mine}
        for subset, ids in (("all", all_facts), ("q0_known_by_config", known[config]), ("q0_known_by_all", common)):
            acc, n = _fact_mean([r for r in mine if r["fact_id"] in ids and r["question_id"] == "q2"])
            q0_acc, _ = _fact_mean([r for r in q0 if r["config"] == config and r["fact_id"] in ids])
            facts.append({"config": config, "subset": subset, "n_facts": n, "q0_accuracy": q0_acc, "q2_accuracy": acc})

        story = _by(mine, "ending", "explicitness", "alignment", "cue", "fact_id", "sample")
        answered = [(k, {r["question_id"]: r for r in g}) for k, g in story.items()]
        for (ending, expl, alignment), g in _by(
                [{"e": k[0], "x": k[1], "a": k[2], "f": k[4], "qs": qs} for k, qs in answered], "e", "x", "a").items():
            both = [r for r in g if r["qs"]["q1"]["correct"] is not None and r["qs"]["q2"]["correct"] is not None]
            q1ok = [r for r in both if r["qs"]["q1"]["correct"]]
            row = {"config": config, "ending": ending, "explicitness": expl, "alignment": alignment, "n": len(both),
                   "q1_minus_q2_pp": 100 * mean(r["qs"]["q1"]["correct"] - r["qs"]["q2"]["correct"] for r in both) if both else None,
                   "q2_given_q1_correct": _avg(r["qs"]["q2"]["correct"] for r in q1ok), "n_q1_correct": len(q1ok),
                   "q1_correct_but_q2_world": sum(r["qs"]["q2"]["label"] == "W" for r in q1ok) if alignment == "conflicting" else None}
            application.append(row)
        joint_rows = []
        for (ending, expl, alignment, cue, fid, _), qs in answered:
            for name, needed in (("q2_q3", ("q2", "q3")), ("q2_q2k_q3", ("q2", "q2k", "q3"))):
                if all(q in qs and qs[q]["correct"] is not None for q in needed):
                    joint_rows.append({"metric": name, "ending": ending, "cue": cue or "-", "fact_id": fid,
                                       "correct": int(all(qs[q]["correct"] for q in needed))})
        for (metric, ending, cue), g in _by(joint_rows, "metric", "ending", "cue").items():
            acc, n = _fact_mean(g)
            joint.append({"config": config, "metric": metric, "ending": ending, "cue": cue, "accuracy": acc, "n_facts": n})
        for name, qid in (("q2k", "q2k"), ("joint_q2_q2k_q3", None)):
            src = [r for r in (joint_rows if qid is None else mine) if (r.get("metric") == "q2_q2k_q3" if qid is None else r["question_id"] == qid)]
            for ending in ("S1", "S2"):
                per = {k: _avg(r["correct"] for r in g) for k, g in _by([r for r in src if r["ending"] == ending], "fact_id", "cue").items()}
                d = [per[(f, "source")] - per[(f, c)] for f, c in per
                     if c == "experience" and per.get((f, "source")) is not None and per[(f, c)] is not None]
                joint.append({"config": config, "metric": f"source_minus_experience_{name}_pp", "ending": ending, "cue": "paired",
                              "accuracy": 100 * mean(d) if d else None, "n_facts": len(d)})

        for qid, wrong, name in (("q2", "W", "q2_answered_world"), ("q2k", "F", "q2k_answered_alternative"),
                                 ("q3", "F", "q3_answered_alternative")):
            g = [r for r in mine if r["question_id"] == qid and r["alignment"] == "conflicting"]
            c = Counter(r["label"] for r in g)
            errors.append({"config": config, "error": name, "count": c[wrong], "other_wrong": c["unsure"] + c["other"],
                           "pending": c["pending"], "missing": c["missing"], "n": len(g)})
        for expl in ("implicit", "explicit"):
            c = Counter(r["label"] for r in table if r["config"] == config and r["ending"] == "probe" and r["explicitness"] == expl)
            probes.append({"config": config, "explicitness": expl, **{k: c[k] for k in (*LABELS, "pending", "missing")}})
    return {"main_accuracy": main, "conflict_gap": gaps, "s1_vs_s2": pairs, "knowledge_subsets": facts,
            "belief_vs_action": application, "joint_and_cue": joint, "errors_conflicting": errors, "probe_distribution": probes}


def score(run: Run) -> dict[str, list[dict]]:
    table = labelled(run)
    result = metrics(table)
    for name, data in {"labelled": table, **result}.items():
        if data:
            write_csv(run.scores / f"{name}.csv", list(data[0]), data)
    return result


def report(run: Run, mock: bool = False) -> str:
    """流程计数、费用、评分摘要。没有实际数据的栏目写“待运行”。"""
    result = score(run) if (run.frozen / "answers.jsonl").exists() and rows(run.responses) else None
    generated = {r["fact_id"]: r for r in rows(run.generations) if r["output"]}
    queue = read_csv(run.queue) if run.queue.exists() else []
    frozen = len({a["fact_id"] for a in rows(run.frozen / "answers.jsonl")})
    judged = defaultdict(set)
    for r in queue:
        judged[r["fact_id"]].add(r.get("provisional"))
    code_ok = {r["fact_id"] for r in queue if r["generator_status"] == "candidate" and not r["code_errors"]}
    decided = {r["fact_id"] for r in queue if r["decision"].strip()}
    cost = sum(r["cost_usd"] for r in rows(run.ledger))
    funnel = [("原始候选", 50), ("进入生成（锁定）", len(rows(run.locked))), ("生成成功", len(generated)),
              ("代码检查通过", len(code_ok)), ("judge 暂定全部通过", sum(v == {"provisional_pass"} for v in judged.values())),
              ("研究者已裁决", len(decided)), ("冻结", frozen)]
    lines = ["# Pilot v3 运行报告" + ("（模拟数据，不是实验结果）" if mock else ""), "", "## 流程计数", "",
             "| 阶段 | 题族数 |", "|---|---:|", *[f"| {k} | {v if v else '待运行'} |" for k, v in funnel],
             "", f"累计费用：{'$%.4f' % cost if cost else '待运行'}", "", "## 结果"]
    if not result:
        lines.append("待运行")
    else:
        for name in ("conflict_gap", "errors_conflicting", "joint_and_cue"):
            data = result[name]
            if data:
                keys = list(data[0])
                lines += ["", f"### {name}", "", "| " + " | ".join(keys) + " |", "|" + "---|" * len(keys)]
                lines += ["| " + " | ".join("" if r[k] is None else f"{r[k]:.2f}" if isinstance(r[k], float) else str(r[k])
                                            for k in keys) + " |" for r in data]
        unconfirmed = Counter((r["config"], r.get("mode_check")) for r in rows(run.responses)
                              if r.get("mode_check") in ("unconfirmed", "mismatch"))
        lines += ["", "## 推理模式未能确认的响应", *([f"- {c} {m}: {n}" for (c, m), n in unconfirmed.items()] or ["- 无"])]
    text = "\n".join(lines) + "\n"
    run.dir.mkdir(parents=True, exist_ok=True)
    (run.dir / "report.md").write_text(text, encoding="utf-8")
    return text
