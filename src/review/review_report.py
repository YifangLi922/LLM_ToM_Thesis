"""zero-shot vs few-shot 对比报告（evaluation_rubric_v0_1.md §6；计划 §6.3）。**只有这里才用 blind_map.json 揭盲。**

口径（每个比例都写明分子/分母，分母不混用）：
  planned slots        = 事实数（每个等级各一个 fact×level 槽位）
  valid bundle         = 槽位状态不是 not_attempted / bundle_infeasible / bundle_rejected
  initial candidates   = 有第 1 次尝试候选的槽位数（首次接受率的分母）
  first-pass accept    = 第 1 次尝试的候选 + 最终“接受”
  final accept         = 任意尝试次数的最终候选 + “接受”（尚未计入研究者的修改）
  “接受” = 研究者决定为 accept 者；没有研究者决定时 = 全部 judge 一致 accept（provisional，不是人工验证）
  level compliance     = 两个分支的盲判等级都等于预定等级 / 可分类（非 Unclear）的已审单元
  修改后的最终通过率不在此混算（研究者决定 revise 的单独列出）。
4 个事实只是开发样本：不做显著性检验，不证明 few-shot 普遍有效。
"""
from __future__ import annotations

import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from core.common import read_jsonl
from generation.config_v2 import PilotV2Config
from fewshot.demos import DemoPool
from review.review_pipeline import ARMS, load_candidates, load_units, review_dir
from generation.schemas_v2 import LEVELS

NOT_VALID_BUNDLE = {"not_attempted", "bundle_infeasible", "bundle_rejected"}


def ngrams(text: str, n: int = 4) -> set[tuple[str, ...]]:
    w = re.findall(r"[a-z0-9']+", text.lower())
    return {tuple(w[i:i + n]) for i in range(max(0, len(w) - n + 1))}


def jaccard(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if a and b else 0.0


def answer_format(golds: list[str]) -> str:
    if all(re.fullmatch(r"\s*\d+([.,]\d+)?(\s+[A-Za-z-]+)?\s*", g) for g in golds):
        return "numeric"
    if all(re.search(r"\b(january|february|march|april|may|june|july|august|september|october|november|december|monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b", g, re.I) for g in golds):
        return "date/weekday"
    return "text"


def downstream_text(c: dict[str, Any], frozen_backbone: str | None) -> str:
    bb = c["story_backbone"]
    return bb[len(frozen_backbone):] if frozen_backbone and bb.startswith(frozen_backbone) else bb


def load_researcher_decisions(exp_dir: Path) -> dict[str, dict[str, Any]]:
    p = review_dir(exp_dir) / "researcher_decisions.jsonl"
    return {r["blind_id"]: r for r in read_jsonl(p)} if p.exists() else {}


def effective_status(summary: dict[str, Any] | None, decision: dict[str, Any] | None) -> str:
    """accepted / revise / rejected（研究者）、accepted_provisional（judge 一致）、pending（待复核）、not_reviewed。"""
    if decision:
        return {"accept": "accepted", "revise": "revise", "reject": "rejected"}[decision["decision"]]
    if summary is None:
        return "not_reviewed"
    return "accepted_provisional" if summary["status"] == "provisional_accept" else "pending"


def _ratio(n: int, d: int) -> str:
    return f"{n}/{d} ({100 * n / d:.0f}%)" if d else f"{n}/0 (n/a)"


def build_report(exp_dir: Path, cfg: PilotV2Config, pool: DemoPool | None = None) -> Path:
    exp_dir = Path(exp_dir)
    rdir = review_dir(exp_dir)
    out_dir = rdir / "report"
    out_dir.mkdir(parents=True, exist_ok=True)
    levels = list(cfg.experiment.target_levels)
    bmap = json.loads((rdir / "blind_map.json").read_text(encoding="utf-8"))["units"]
    units = {u["blind_id"]: u for u in load_units(exp_dir)}
    by_cid = {u["candidate_id"]: u for u in units.values()}
    summaries = {s["blind_id"]: s for s in read_jsonl(rdir / "unit_summary.jsonl")}
    judgments = read_jsonl(rdir / "judgments.jsonl")
    decisions = load_researcher_decisions(exp_dir)
    cands = load_candidates(exp_dir)
    ledger = {}
    rs = exp_dir / "run_summary.json"
    if rs.exists():
        for r in json.loads(rs.read_text(encoding="utf-8"))["slots"]:
            ledger[(r["arm"], r["fact_id"], r["level"])] = r
    fact_ids = sorted({c["fact_id"] for c in cands} | {k[1] for k in ledger})
    demo_down: list[set] = []
    if pool is not None:
        for row in pool.family.values():
            bb, fb = row["output"]["story_backbone"], row["input"]["shared_belief_context"]["backbone"]
            demo_down.append(ngrams(bb[len(fb):] if bb.startswith(fb) else bb))
    j_by_unit: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for j in judgments:
        j_by_unit[j["blind_id"]].append(j)

    slot: dict[tuple, dict[str, Any]] = {}
    for arm in ARMS:
        for f in fact_ids:
            for lv in levels:
                att = sorted([c for c in cands if (c["method"], c["fact_id"], c["reasoning_demand"]) == (arm, f, lv)], key=lambda c: c["attempt"])
                final = att[-1] if att else None
                u = by_cid.get(final["candidate_id"]) if final else None
                bid = u["blind_id"] if u else None
                st = effective_status(summaries.get(bid), decisions.get(bid)) if bid else "not_reviewed"
                dup = None
                if final and demo_down:
                    fz = exp_dir / "shared_context" / f"{f}.frozen.json"
                    fb = json.loads(fz.read_text(encoding="utf-8"))["backbone"] if fz.exists() else None
                    dup = max(jaccard(ngrams(downstream_text(final, fb)), d) for d in demo_down)
                slot[(arm, f, lv)] = {
                    "arm": arm, "fact_id": f, "level": lv, "ledger_status": (ledger.get((arm, f, lv)) or {}).get("status"),
                    "ledger_reason": (ledger.get((arm, f, lv)) or {}).get("reason"), "attempts": len(att), "first": att[0] if att else None,
                    "final": final, "blind_id": bid, "effective": st, "summary": summaries.get(bid), "near_dup": dup,
                    "judgments": j_by_unit.get(bid, [])}

    # ------------------------------------------------------------------ 汇总表
    rows: list[dict[str, Any]] = []
    for arm in ARMS:
        for lv in levels + ["ALL"]:
            S = [s for (a, f, l), s in slot.items() if a == arm and (lv == "ALL" or l == lv)]
            planned = len(S)
            valid = [s for s in S if s["ledger_status"] is not None and s["ledger_status"] not in NOT_VALID_BUNDLE]
            initial = [s for s in S if s["first"] is not None]
            generated = [s for s in S if s["final"] is not None]
            rendered = [s for s in generated if s["final"].get("variants")]
            first_struct = [s for s in initial if s["first"]["validation_status"] == "needs_human_review"]
            final_struct = [s for s in generated if s["final"]["validation_status"] == "needs_human_review"]
            reviewed = [s for s in S if s["blind_id"]]
            acc = lambda s: s["effective"] in ("accepted", "accepted_provisional")          # noqa: E731
            first_acc = [s for s in reviewed if s["final"]["attempt"] == 1 and acc(s)]
            final_acc = [s for s in reviewed if acc(s)]
            comp = Counter((s["summary"] or {}).get("level_compliance") for s in reviewed)
            classifiable = comp["match"] + comp["mismatch"]
            c2 = Counter(x["c2"][k] for s in reviewed for x in s["judgments"] if x.get("c2") for k in ("aligned_implicit", "conflicting_implicit"))
            c8 = Counter(x["c8"] for s in reviewed for x in s["judgments"] if x.get("c8"))
            rows.append({
                "arm": arm, "level": lv, "planned_slots": planned, "valid_bundles": len(valid),
                "bundle_infeasible": sum(s["ledger_status"] == "bundle_infeasible" for s in S), "bundle_rejected": sum(s["ledger_status"] == "bundle_rejected" for s in S),
                "not_attempted": sum(s["ledger_status"] == "not_attempted" for s in S), "generation_failed": sum(s["ledger_status"] == "generation_failed" for s in S),
                "initial_candidates": len(initial), "rendered_families": len(rendered), "first_attempt_structural_pass": len(first_struct),
                "final_structural_pass": len(final_struct), "reviewed": len(reviewed), "first_pass_accept": len(first_acc), "final_accept": len(final_acc),
                "revise": sum(s["effective"] == "revise" for s in S), "rejected": sum(s["effective"] == "rejected" for s in S), "pending": sum(s["effective"] == "pending" for s in S),
                "first_pass_accept_rate": _ratio(len(first_acc), len(initial)), "yield_first_pass": _ratio(len(first_acc), planned), "yield_final": _ratio(len(final_acc), planned),
                "cond_valid_bundle": _ratio(len(valid), planned), "cond_generated_of_valid": _ratio(len(generated), len(valid)),
                "cond_structural_of_generated": _ratio(len(final_struct), len(generated)), "cond_accept_of_structural": _ratio(len(final_acc), len(final_struct)),
                "level_match": _ratio(comp["match"], classifiable), "level_mismatch": comp["mismatch"], "level_unclear": comp["unclear"], "level_incomplete": comp["incomplete"],
                "c2_counts": dict(sorted(c2.items())), "c8_counts": dict(sorted(c8.items())),
                "action_types": dict(Counter(s["final"]["action_type"] for s in generated)),
                "op_sequences": dict(Counter("→".join(s["final"]["auxiliary_operation_types"]) or "(none)" for s in generated)),
                "answer_formats": dict(Counter(answer_format([s["final"]["proposed_gold"]["aligned"]["q2"], s["final"]["proposed_gold"]["conflicting"]["q2"]]) for s in generated)),
                "near_dup_ge_0.5": sum((s["near_dup"] or 0) >= 0.5 for s in generated),
                "max_near_dup": round(max([s["near_dup"] or 0 for s in generated] or [0]), 3),
            })
    with open(out_dir / "summary_by_arm_level.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows({k: (json.dumps(v, ensure_ascii=False) if isinstance(v, dict) else v) for k, v in r.items()} for r in rows)

    # 保留 0/1/2/3 个等级的事实数
    triplets = {}
    for arm in ARMS:
        cnt = Counter(sum(1 for lv in levels if slot[(arm, f, lv)]["effective"] in ("accepted", "accepted_provisional")) for f in fact_ids)
        triplets[arm] = {k: cnt.get(k, 0) for k in range(len(levels) + 1)}

    # 失败原因（逐准则）
    crit_fail: dict[str, Counter] = {a: Counter() for a in ARMS}
    reasons_by_arm: dict[str, list[str]] = {a: [] for a in ARMS}
    for s in slot.values():
        for x in s["judgments"]:
            for c, lab in (x.get("hard") or {}).items():
                if lab != "Pass":
                    crit_fail[s["arm"]][f"{c.upper()} {lab}"] += 1
                    reasons_by_arm[s["arm"]].append(f"{s['fact_id']}-{s['level']} [{x['judge_id']}] {c.upper()} {lab}: {(x.get('hard_reasons') or {}).get(c, '')[:200]}")
            if x.get("c5_status") in ("mismatch", "unclear"):
                crit_fail[s["arm"]][f"C5 {x['c5_status']}"] += 1

    # ------------------------------------------------------------------ 配对表
    with open(out_dir / "paired_slots.csv", "w", encoding="utf-8", newline="") as f:
        cols = ["fact_id", "level", "zero_shot_status", "few_shot_status", "zero_shot_effective", "few_shot_effective", "zero_shot_action_ops", "few_shot_action_ops",
                "zero_shot_level_compliance", "few_shot_level_compliance", "zero_shot_Q2_gold", "few_shot_Q2_gold"]
        w = csv.writer(f)
        w.writerow(cols)
        for fid in fact_ids:
            for lv in levels:
                z, g = slot[("zero_shot", fid, lv)], slot[("few_shot", fid, lv)]
                fmt = lambda s: (f"{s['final']['action_type']} {'→'.join(s['final']['auxiliary_operation_types']) or '-'}" if s["final"] else "")      # noqa: E731
                gold = lambda s: (f"{s['final']['proposed_gold']['aligned']['q2']} | {s['final']['proposed_gold']['conflicting']['q2']}" if s["final"] else "")   # noqa: E731
                w.writerow([fid, lv, z["ledger_status"], g["ledger_status"], z["effective"], g["effective"], fmt(z), fmt(g),
                            (z["summary"] or {}).get("level_compliance", ""), (g["summary"] or {}).get("level_compliance", ""), gold(z), gold(g)])
    ag = json.loads((rdir / "agreement.json").read_text(encoding="utf-8"))
    with open(out_dir / "judge_agreement.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["criterion", "n_units_with_2plus_judges", "unanimous", "unanimous_rate", "mean_pairwise_agreement"])
        for k, v in ag["criteria"].items():
            w.writerow([k, v["n_units"], v["unanimous"], v["unanimous_rate"], v["mean_pairwise_agreement"]])

    # ------------------------------------------------------------------ Markdown
    L = [f"# zero-shot vs few-shot 对比报告（{cfg.experiment.experiment_id}）", "",
         "> **探索性开发试验**：4 个事实，不做显著性检验，不能证明 few-shot 普遍有效；同一事实派生的题目不是独立样本。",
         "> “接受”= 研究者决定 accept；尚无研究者决定时 = 全部 judge 一致 accept（provisional，**不是人工验证**）。judge 一致不等于有效。",
         f"> 事实：{fact_ids}；等级：{levels}；judges：{ag['judges']}。盲审记录与映射在 `review/`。", "", "## 1. 槽位与通过率（分母逐项写明）", "",
         "| 方法 | 等级 | 计划槽位 | 有效 bundle | 首次候选 | 已渲染 | 结构检查通过(最终) | 已审 | 首次接受 | 首次接受率(接受/首次候选) | 总体 yield(首次/计划) | 总体 yield(最终/计划) | 待复核 | revise | 拒绝 |",
         "|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|---:|---:|---:|"]
    for r in rows:
        L.append(f"| {r['arm']} | {r['level']} | {r['planned_slots']} | {r['valid_bundles']} | {r['initial_candidates']} | {r['rendered_families']} | {r['final_structural_pass']} | {r['reviewed']} | "
                 f"{r['first_pass_accept']} | {r['first_pass_accept_rate']} | {r['yield_first_pass']} | {r['yield_final']} | {r['pending']} | {r['revise']} | {r['rejected']} |")
    L += ["", "### 失败与缺失（区分生成失败与筛选拒绝）", "", "| 方法 | 等级 | bundle 不可行 | bundle 被拒 | 未尝试 | 生成失败 | 条件通过率：有效bundle/计划 | 生成/有效bundle | 结构通过/已生成 | 接受/结构通过 |", "|---|---|---:|---:|---:|---:|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['arm']} | {r['level']} | {r['bundle_infeasible']} | {r['bundle_rejected']} | {r['not_attempted']} | {r['generation_failed']} | {r['cond_valid_bundle']} | "
                 f"{r['cond_generated_of_valid']} | {r['cond_structural_of_generated']} | {r['cond_accept_of_structural']} |")
    L += ["", "## 2. 独立 D-level 匹配（C5，盲判）", "", "| 方法 | 等级 | 两分支都等于预定等级 / 可分类 | 不匹配 | Unclear | 未完成 |", "|---|---|---|---:|---:|---:|"]
    for r in rows:
        L.append(f"| {r['arm']} | {r['level']} | {r['level_match']} | {r['level_mismatch']} | {r['level_unclear']} | {r['level_incomplete']} |")
    L += ["", "## 3. C2 / C8 评分分布（各 judge、各分支合计）", "", "| 方法 | 等级 | C2 分布 | C8 分布 |", "|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['arm']} | {r['level']} | {r['c2_counts']} | {r['c8_counts']} |")
    L += ["", "## 4. 多样性与近重复", "", "| 方法 | 等级 | action type | 操作序列 | 答案形式 | 与示范近重复(4-gram Jaccard≥0.5) | 最大相似度 |", "|---|---|---|---|---|---:|---:|"]
    for r in rows:
        L.append(f"| {r['arm']} | {r['level']} | {r['action_types']} | {r['op_sequences']} | {r['answer_formats']} | {r['near_dup_ge_0.5']} | {r['max_near_dup']} |")
    L += ["", "## 5. 每个事实保留的等级数（接受口径同上；完整 triplet = 3）", "", "| 方法 | 保留 0 个 | 1 个 | 2 个 | 3 个（完整 triplet） |", "|---|---:|---:|---:|---:|"]
    for arm in ARMS:
        t = triplets[arm]
        L.append(f"| {arm} | " + " | ".join(str(t.get(k, 0)) for k in range(len(levels) + 1)) + " |")
    L += ["", "## 6. 逐准则的失败/不确定（单元×judge 计数）与理由示例", ""]
    for arm in ARMS:
        L += [f"**{arm}**：{dict(crit_fail[arm]) or '（无）'}", ""] + [f"- {r}" for r in reasons_by_arm[arm][:12]] + [""]
    L += ["## 7. judge 一致率（原始；仅含有 ≥2 个完成 judge 的单元；不是有效性证明）", "", "| 准则 | 单元数 | 完全一致 | 完全一致率 | 平均两两一致率 |", "|---|---:|---:|---|---|"]
    for k, v in ag["criteria"].items():
        L.append(f"| {k} | {v['n_units']} | {v['unanimous']} | {v['unanimous_rate']} | {v['mean_pairwise_agreement']} |")
    L += ["", "## 8. 说明", "", "- 配对表（同一事实/等级 zero vs few）：`report/paired_slots.csv`；汇总：`report/summary_by_arm_level.csv`。",
          "- 研究者决定写在 `review/researcher_decisions.jsonl`（blind_id, decision=accept|revise|reject, note, edit_minutes）；写好后重新运行 report 即可纳入。",
          "- 修改后的最终通过率、人工修改工作量需由研究者决定与记录后另行汇总，不与首次接受率混算。",
          "- 不要根据被测模型的 Q0–Q3 正确率选择造题方法。"]
    path = out_dir / "comparison_report.md"
    path.write_text("\n".join(L) + "\n", encoding="utf-8")
    return path


# =========================================================================== 可读的“题目 + 评审员判断”汇总（给研究者逐题阅读）
def merged_story(c: dict[str, Any]) -> str:
    """把四个条件合成一份：claim 处写 [aligned ｜ conflicting]，explicit 多出的固定句写 ⟨…⟩。"""
    agent = c["agent_name"]
    ins = f" ⟨{agent} believes that {c['belief_proposition_aligned']}. ｜ {c['belief_proposition_conflicting']}.⟩"
    return (c["story_backbone"].replace("{{CLAIM_SPAN}}", f"**[{c['claim_span_aligned']} ｜ {c['claim_span_conflicting']}]**")
            .replace("{{BELIEF_INSERTION}}", ins))


def build_story_sheet(exp_dir: Path, cfg: PilotV2Config) -> Path:
    """逐事实、逐等级列出 zero-shot 与 few-shot 的题目（合并故事、Q1–Q3、预定答案、操作链）、程序检查提示，以及各评审员的判断。
    已揭盲（研究者阅读用）；不是发给 judge 的内容。"""
    exp_dir = Path(exp_dir)
    rdir = review_dir(exp_dir)
    levels = list(cfg.experiment.target_levels)
    units = {u["candidate_id"]: u for u in load_units(exp_dir)}
    summ = {s["blind_id"]: s for s in read_jsonl(rdir / "unit_summary.jsonl")}
    judg: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in read_jsonl(rdir / "judgments.jsonl"):
        judg[r["blind_id"]].append(r)
    cands = load_candidates(exp_dir)
    ledger = {}
    if (exp_dir / "run_summary.json").exists():
        for r in json.loads((exp_dir / "run_summary.json").read_text(encoding="utf-8"))["slots"]:
            ledger[(r["arm"], r["fact_id"], r["level"])] = r
    decisions = load_researcher_decisions(exp_dir)
    facts = sorted({c["fact_id"] for c in cands} | {k[1] for k in ledger})
    L = ["# 题目与评审员判断（逐题阅读版）", "",
         "说明：每个故事用一份“合并故事”表示四个条件：**[真 ｜ 假]** 是 aligned / conflicting 唯一不同的来源声明；⟨…⟩ 是 explicit 条件多出的那一句。",
         "评审员判断是 LLM 的独立意见，一致不等于人工验证；“预定等级”是生成时的设计目标。", ""]
    for fid in facts:
        L += [f"## {fid}", ""]
        for lv in levels:
            L += [f"### {fid} · {lv}", ""]
            for arm in ARMS:
                att = sorted([c for c in cands if (c["method"], c["fact_id"], c["reasoning_demand"]) == (arm, fid, lv)], key=lambda c: c["attempt"])
                led = ledger.get((arm, fid, lv), {})
                L.append(f"#### {arm}  （槽位状态：{led.get('status', '—')}{'；' + str(led.get('reason')) if led.get('reason') else ''}；尝试 {len(att)} 次）")
                if not att:
                    L += ["", "（没有生成候选）", ""]
                    continue
                for c in att[:-1]:
                    errs = [i["message"] for i in c["issues"] if i["severity"] == "error"]
                    L.append(f"- 第 {c['attempt']} 次尝试未通过程序检查：{'；'.join(errs)[:300]}")
                c = att[-1]
                u = units.get(c["candidate_id"])
                g = c["proposed_gold"]
                L += ["", f"> {merged_story(c)}", "",
                      f"- **Q1**：{c['questions']['q1']} → {g['aligned']['q1']} ｜ {g['conflicting']['q1']}",
                      f"- **Q2**：{c['questions']['q2']} → **{g['aligned']['q2']}** ｜ **{g['conflicting']['q2']}**",
                      f"- **Q3**：{c['questions']['q3']} → {g['q3']}",
                      f"- 预定：{c['reasoning_demand']}，行动类型 {c['action_type']}，操作 {c['auxiliary_operation_types'] or '无'}；implicit 词数 {max(c['word_counts'].get('implicit_aligned', 0), c['word_counts'].get('implicit_conflicting', 0))}"]
                for br, key in (("aligned", "reasoning_chain_aligned"), ("conflicting", "reasoning_chain_conflicting")):
                    for k, st in enumerate(c[key], 1):
                        L.append(f"  - 操作链 {br} #{k} {st['operation_type']}：{st['input']} → {st['output']}")
                warns = [f"{i['code']}" for i in c["issues"] if i["severity"] == "warning"]
                if c["validation_status"] == "auto_rejected":
                    L.append(f"- ⚠ 程序检查未通过：{'；'.join(i['message'] for i in c['issues'] if i['severity'] == 'error')[:400]}")
                elif warns:
                    L.append(f"- 程序检查提示（warning）：{', '.join(warns)}")
                if u is None:
                    L += ["- （未送审）", ""]
                    continue
                s = summ[u["blind_id"]]
                dec = decisions.get(u["blind_id"])
                L += ["", f"**评审结果**（盲化编号 {u['blind_id']}）：{s['status']}；盲判等级匹配={s['level_compliance']}；fail_signal={s['fail_signal']}" + (f"；研究者决定：{dec['decision']}" if dec else "")]
                for x in sorted(judg[u["blind_id"]], key=lambda r: r["judge_id"]):
                    if x["decision"] is None:
                        L.append(f"- {x['judge_id']}：未完成（{x['reasons']}）")
                        continue
                    hard = " ".join(f"{k.upper()}={v}" for k, v in x["hard"].items())
                    L.append(f"- **{x['judge_id']}**：决定 {x['decision']}；盲判等级 aligned={x['c5_classes']['aligned']}、conflicting={x['c5_classes']['conflicting']}"
                             f"（操作 {x['c5_operations']['aligned']} / {x['c5_operations']['conflicting']}）；{hard}；C2={x['c2']['aligned_implicit']}/{x['c2']['conflicting_implicit']}、C8={x['c8']}")
                    for k, why in (x.get("hard_reasons") or {}).items():
                        L.append(f"  - {k.upper()}：{why}")
                    L.append(f"  - 总评：{x['decision_reason']}")
                L.append("")
    path = rdir / "report" / "stories_and_judgments_ZH.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(L) + "\n", encoding="utf-8")
    return path
