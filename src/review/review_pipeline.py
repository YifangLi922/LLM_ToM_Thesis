"""材料验证（盲审）流水线：prepare（盲化）→ run（judge 调用，可续跑）→ aggregate（规则决定 + 一致性）。

遵循 evaluation_rubric_v0_1.md §5 与计划 §6.2：
  * 盲化：每个待审的 family 得到随机的 blind_id（固定 seed、可复现）；盲化 ID→真实 ID 的映射单独保存在 blind_map.json，**不发给 judge**；
  * 每个 judge 独立工作，互相看不到对方结果；阶段 A（孤立 implicit / explicit 故事）先于阶段 B（完整家族）；
  * 决定规则是 rubric §5 的暂定规则（review_pipeline.rule_decision）：全部硬性标准 Pass、两个分支的盲判等级都等于预定等级、
    C2/C8 ≥ 2 且无未决 flag 才是 accept；任何 Fail 提示 reject_suggested；**不用多数票覆盖实质性失败**，
    只有“全部 judge 一致 accept”才是 provisional_accept，其余一律交研究者复核；
  * 每次 judge 调用的完整结果保存为独立文件（独占创建，不覆盖）；已有文件续跑时直接复用；纯 API 错误与不可解析输出不保存（续跑时重试）
    但会记入 api_errors.jsonl / failed_calls.jsonl；
  * judge 一致不等于人工验证；所有输出都标注 human_validated=False。
"""
from __future__ import annotations

import json
import random
import threading
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
from pathlib import Path
from typing import Any, Callable

from core.common import now_iso, canonical_json, read_jsonl, sha256_text, write_jsonl
from generation.config_v2 import JudgeCfg, PilotV2Config
from review.judge_client import JudgeCall, call_judge
from review.judge_prompts import (
    assert_blind, instructions, instructions_hash, rubric_version, stage_a1_payload, stage_a2_payload, stage_b_payload, stage_c_payload,
)
from core.schemas import KnowledgeRecord
from review.schemas_judge import (
    A1Output, A2Output, BOutput, COutput, HARD_CRITERIA, STAGE_MODELS, STAGE_SCHEMA_NAMES, score_value,
)

ARMS = ("zero_shot", "few_shot")
CONDS_A1 = ("implicit_aligned", "implicit_conflicting")
CONDS_A2 = ("explicit_aligned", "explicit_conflicting")
BLIND_NOTE = "DO NOT SHARE WITH JUDGES OR WITH REVIEWERS WHO SHOULD STAY BLIND TO THE GENERATION METHOD."


class ReviewMismatch(RuntimeError):
    """已准备好的盲审与当前候选不一致（请使用新的实验目录，不要覆盖旧结果）。"""


def review_dir(exp_dir: Path) -> Path:
    return Path(exp_dir) / "review"


# =========================================================================== 1. 准备：盲化
def load_candidates(exp_dir: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for arm in ARMS:
        p = Path(exp_dir) / arm / "candidates.jsonl"
        if p.exists():
            rows += read_jsonl(p)
    return rows


def _unit(c: dict[str, Any], fact: KnowledgeRecord, shared_backbone: str | None, exp_id: str) -> dict[str, Any]:
    return {"arm": c["method"], "fact_id": c["fact_id"], "level": c["reasoning_demand"], "candidate_id": c["candidate_id"],
            "attempt": c["attempt"], "experiment_id": exp_id, "candidate": c, "stories": c["variants"], "questions": c["questions"],
            "gold": c["proposed_gold"], "action_type": c["action_type"], "fact": fact.model_dump(), "shared_backbone": shared_backbone}


def prepare(exp_dir: Path, cfg: PilotV2Config, facts: list[KnowledgeRecord]) -> dict[str, Any]:
    """选出待审单元（每个 arm×事实×等级取最后一次尝试且通过程序检查者），分配盲化 ID，写出内部文件与映射。"""
    exp_dir = Path(exp_dir)
    rdir = review_dir(exp_dir)
    by_fact = {f.fact_id: f for f in facts}
    slots: dict[tuple, list[dict[str, Any]]] = defaultdict(list)
    for c in load_candidates(exp_dir):
        slots[(c["method"], c["fact_id"], c["reasoning_demand"])].append(c)
    units, not_reviewed = [], []
    for key in sorted(slots):
        attempts = sorted(slots[key], key=lambda c: c["attempt"])
        final = attempts[-1]
        for c in attempts[:-1]:
            not_reviewed.append({"candidate_id": c["candidate_id"], "reason": f"superseded by attempt {final['attempt']} (status {c['validation_status']})"})
        if final["validation_status"] != "needs_human_review" or final.get("variants") is None:
            not_reviewed.append({"candidate_id": final["candidate_id"], "reason": f"failed programmatic checks ({final['validation_status']})"})
            continue
        fz = exp_dir / "shared_context" / f"{key[1]}.frozen.json"
        backbone = json.loads(fz.read_text(encoding="utf-8"))["backbone"] if fz.exists() else None
        units.append(_unit(final, by_fact[key[1]], backbone, cfg.experiment.experiment_id))
    if not units:
        raise ReviewMismatch("没有通过程序检查、可送审的候选")
    order = list(range(len(units)))
    random.Random(f"{cfg.review.blind_seed}|units").shuffle(order)
    for rank, idx in enumerate(order, start=1):
        units[idx]["blind_id"] = f"B{rank:03d}"
    groups: dict[tuple, list[dict[str, Any]]] = defaultdict(list)
    for u in units:
        groups[(u["arm"], u["fact_id"])].append(u)
    gkeys = [k for k in sorted(groups) if len(groups[k]) >= 2]
    random.Random(f"{cfg.review.blind_seed}|groups").shuffle(gkeys)
    group_map = {f"G{i:03d}": {"arm": k[0], "fact_id": k[1], "blind_ids": sorted(u["blind_id"] for u in groups[k])} for i, k in enumerate(gkeys, 1)}
    units.sort(key=lambda u: u["blind_id"])
    manifest = {
        "created_at": now_iso(), "blind_seed": cfg.review.blind_seed, "rubric_version": rubric_version(),
        "instruction_sha256": {s: instructions_hash(s) for s in STAGE_MODELS}, "n_units": len(units), "n_groups": len(group_map),
        "candidate_ids": sorted(u["candidate_id"] for u in units), "not_reviewed": not_reviewed,
        "human_validated": False,
    }
    mpath = rdir / "prepare_manifest.json"
    if mpath.exists():
        old = json.loads(mpath.read_text(encoding="utf-8"))
        if old["candidate_ids"] != manifest["candidate_ids"] or old["blind_seed"] != manifest["blind_seed"]:
            raise ReviewMismatch("review/ 已按另一批候选准备过。候选变化后请使用新的实验目录，不要覆盖旧的盲审。")
        return old
    rdir.mkdir(parents=True, exist_ok=True)
    write_jsonl(rdir / "units_internal.jsonl", units)
    (rdir / "blind_map.json").write_text(json.dumps({
        "WARNING": BLIND_NOTE,
        "units": {u["blind_id"]: {"arm": u["arm"], "fact_id": u["fact_id"], "level": u["level"], "candidate_id": u["candidate_id"], "attempt": u["attempt"]} for u in units},
        "groups": group_map}, ensure_ascii=False, indent=1), encoding="utf-8")
    mpath.write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    return manifest


def load_units(exp_dir: Path) -> list[dict[str, Any]]:
    return read_jsonl(review_dir(exp_dir) / "units_internal.jsonl")


def load_groups(exp_dir: Path) -> dict[str, dict[str, Any]]:
    return json.loads((review_dir(exp_dir) / "blind_map.json").read_text(encoding="utf-8"))["groups"]


def call_plan(exp_dir: Path, cfg: PilotV2Config) -> dict[str, Any]:
    units, groups, judges = load_units(exp_dir), load_groups(exp_dir), cfg.review.enabled_judges()
    per_unit = len(CONDS_A1) + len(CONDS_A2) + 1
    return {"units": len(units), "groups": len(groups), "judges": [j.judge_id for j in judges],
            "calls_per_unit_per_judge": per_unit, "stage_A1": len(units) * 2 * len(judges), "stage_A2": len(units) * 2 * len(judges),
            "stage_B": len(units) * len(judges), "stage_C": len(groups) * len(judges),
            "total_min": (len(units) * per_unit + len(groups)) * len(judges),
            "note": "每个调用输出不满足 schema 时最多再重试 max_parse_retries 次；这些重试不在上面的计数里。"}


# =========================================================================== 2. 运行
class Runner:
    def __init__(self, exp_dir: Path, cfg: PilotV2Config, *, caller: Callable[..., JudgeCall] = call_judge):
        self.exp_dir, self.cfg, self.caller = Path(exp_dir), cfg, caller
        self.rdir = review_dir(exp_dir)
        self.lock = threading.Lock()
        self.rv = rubric_version()

    def _log(self, name: str, row: dict[str, Any]) -> None:
        with self.lock:
            with open(self.rdir / name, "a", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps({"at": now_iso(), **row}, ensure_ascii=False) + "\n")

    def _record_path(self, j: JudgeCfg, blind_id: str, stage: str, cond: str | None) -> Path:
        name = f"{blind_id}.{stage}" + (f".{cond}" if cond else "") + ".json"
        return self.rdir / "records" / j.judge_id / name

    def task(self, j: JudgeCfg, unit: dict[str, Any] | None, stage: str, blind_id: str, cond: str | None, payload: dict[str, Any]) -> dict[str, Any] | None:
        """已有记录则复用；否则调用 judge 并保存（仅成功的输出）。返回记录 dict，失败返回 None。"""
        path = self._record_path(j, blind_id, stage, cond)
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
        ins = instructions(stage)
        call = self.caller(j, instructions=ins, payload=payload, schema_model=STAGE_MODELS[stage], schema_name=STAGE_SCHEMA_NAMES[stage],
                           base_url=self.cfg.review.openrouter_base_url, max_api_retries=self.cfg.review.max_api_retries,
                           max_parse_retries=self.cfg.review.max_parse_retries)
        meta = {"judge_id": j.judge_id, "stage": stage, "blind_id": blind_id, "condition": cond, "error_type": call.error_type,
                "error_detail": call.error_detail}
        if not call.ok:
            self._log("api_errors.jsonl" if call.error_type == "api_error" else "failed_calls.jsonl", meta)
            return None
        rec = {"judge_id": j.judge_id, "model_id": j.model_id, "provider": j.provider, "rubric_version": self.rv, "stage": stage,
               "condition": cond, "blind_id": blind_id, "saved_at": now_iso(), "human_validated": False,
               "request": {"instructions_sha256": sha256_text(ins), "payload": payload}, "call": call.log_dict(),
               "output": call.parsed.model_dump(mode="json")}     # type: ignore[union-attr]
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "x", encoding="utf-8", newline="\n") as f:
            json.dump(rec, f, ensure_ascii=False, indent=1)
        return rec

    def unit(self, j: JudgeCfg, u: dict[str, Any]) -> None:
        bid = u["blind_id"]
        a_out: dict[str, Any] = {}
        for cond in CONDS_A1:
            r = self.task(j, u, "A1", bid, cond, stage_a1_payload(u, cond))
            a_out[cond] = r["output"] if r else None
        for cond in CONDS_A2:
            r = self.task(j, u, "A2", bid, cond, stage_a2_payload(u, cond))
            a_out[cond] = r["output"] if r else None
        if any(v is None for v in a_out.values()):
            self._log("failed_calls.jsonl", {"judge_id": j.judge_id, "stage": "B", "blind_id": bid, "error_type": "skipped",
                                              "error_detail": "stage A incomplete; stage B not run (it needs this judge's own blind results)"})
            return
        own = {"aligned": {"implicit_story_review": a_out["implicit_aligned"], "reasoning_demand_classification": a_out["explicit_aligned"]},
               "conflicting": {"implicit_story_review": a_out["implicit_conflicting"], "reasoning_demand_classification": a_out["explicit_conflicting"]}}
        self.task(j, u, "B", bid, None, stage_b_payload(u, own))

    def group(self, j: JudgeCfg, gid: str, units: list[dict[str, Any]]) -> None:
        backbone = next((u["shared_backbone"] for u in units if u.get("shared_backbone")), "")
        self.task(j, None, "C", gid, None, stage_c_payload(units, backbone))

    def run(self) -> dict[str, Any]:
        judges = self.cfg.review.enabled_judges()
        if not judges:
            raise ReviewMismatch("config/pilot2.yaml 的 review.judges 里没有启用的 judge")
        units, groups = load_units(self.exp_dir), load_groups(self.exp_dir)
        by_bid = {u["blind_id"]: u for u in units}
        jobs: list[Callable[[], None]] = [(lambda j=j, u=u: self.unit(j, u)) for j in judges for u in units]
        with ThreadPoolExecutor(max_workers=self.cfg.review.workers) as ex:
            list(ex.map(lambda f: f(), jobs))
        gjobs = [(lambda j=j, gid=gid, g=g: self.group(j, gid, [by_bid[b] for b in g["blind_ids"]])) for j in judges for gid, g in groups.items()]
        with ThreadPoolExecutor(max_workers=self.cfg.review.workers) as ex:
            list(ex.map(lambda f: f(), gjobs))
        return {"judges": [j.judge_id for j in judges], "units": len(units), "groups": len(groups)}


# =========================================================================== 3. 决定规则与汇总
def rule_decision(level: str, c5_status: str, b: BOutput) -> tuple[str, list[str]]:
    """rubric §5 的暂定规则（仅用于开发；不是最终阈值）。返回 (accept|review|reject_suggested, 原因列表)。
    不对失败做平均；任何硬性 Fail 或 judge 建议 reject → reject_suggested；任何 Unclear/低分/flag/C5 不一致 → review。"""
    reasons: list[str] = []
    fails = [c for c in HARD_CRITERIA if getattr(b, c).label == "Fail"]
    unclear = [c for c in HARD_CRITERIA if getattr(b, c).label == "Unclear"]
    reasons += [f"{c.upper()} Fail" for c in fails] + [f"{c.upper()} Unclear" for c in unclear]
    if c5_status == "mismatch":
        reasons.append(f"C5 blind classification differs from intended {level}")
    elif c5_status == "unclear":
        reasons.append("C5 blind classification unclear/missing")
    if b.c5_reconciliation != "agree":
        reasons.append(f"C5 reconciliation: {b.c5_reconciliation}")
    scores = {"C2 aligned implicit": b.c2_aligned_implicit, "C2 conflicting implicit": b.c2_conflicting_implicit, "C8": b.c8}
    for name, sc in scores.items():
        v = score_value(sc)
        if v is None:
            reasons.append(f"{name} Unclear")
        elif v < 2:
            reasons.append(f"{name} = {v}")
    if b.polarity_flag:
        reasons.append("polarity flag")
    if b.leakage_flag:
        reasons.append("leakage/shortcut flag")
    if b.other_flags:
        reasons.append("other flags: " + "; ".join(b.other_flags))
    if b.recommended_decision == "review":
        reasons.append("judge recommends review")
    if fails or b.recommended_decision == "reject":
        if b.recommended_decision == "reject":
            reasons.append("judge recommends reject")
        return "reject_suggested", reasons
    return ("review" if reasons else "accept"), reasons


def c5_status(level: str, a2_aligned: dict[str, Any] | None, a2_conflicting: dict[str, Any] | None) -> tuple[str, dict[str, str | None]]:
    cls = {"aligned": a2_aligned["classification"] if a2_aligned else None, "conflicting": a2_conflicting["classification"] if a2_conflicting else None}
    if any(v is None or v == "Unclear" for v in cls.values()):
        return "unclear", cls
    return ("match" if all(v == level for v in cls.values()) else "mismatch"), cls


def _load_records(exp_dir: Path, judge_id: str) -> dict[tuple, dict[str, Any]]:
    out: dict[tuple, dict[str, Any]] = {}
    for p in sorted((review_dir(exp_dir) / "records" / judge_id).glob("*.json")) if (review_dir(exp_dir) / "records" / judge_id).exists() else []:
        r = json.loads(p.read_text(encoding="utf-8"))
        out[(r["blind_id"], r["stage"], r["condition"])] = r
    return out


def judge_judgment(u: dict[str, Any], j_id: str, recs: dict[tuple, dict[str, Any]]) -> dict[str, Any]:
    bid = u["blind_id"]
    g = lambda stage, cond: (recs.get((bid, stage, cond)) or {}).get("output")        # noqa: E731
    a2a, a2c, b_raw = g("A2", "explicit_aligned"), g("A2", "explicit_conflicting"), g("B", None)
    status5, cls = c5_status(u["level"], a2a, a2c)
    row: dict[str, Any] = {"judge_id": j_id, "blind_id": bid, "level": u["level"], "complete": b_raw is not None, "c5_status": status5, "c5_classes": cls,
                           "c5_operations": {"aligned": a2a and [o["operation_type"] for o in a2a["operations"] if o["necessary"]],
                                             "conflicting": a2c and [o["operation_type"] for o in a2c["operations"] if o["necessary"]]},
                           "c5_bypass": {"aligned": a2a and a2a["bypass_possible"], "conflicting": a2c and a2c["bypass_possible"]},
                           "blind_scores": {c: g("A1", c) and {"c2": g("A1", c)["c2_score"], "c8": g("A1", c)["c8_score"]} for c in CONDS_A1},
                           "human_validated": False}
    if b_raw is None:
        row.update(decision=None, reasons=["stage B missing"])
        return row
    b = BOutput.model_validate(b_raw)
    decision, reasons = rule_decision(u["level"], status5, b)
    row.update(decision=decision, reasons=reasons, hard={c: getattr(b, c).label for c in HARD_CRITERIA},
               hard_reasons={c: getattr(b, c).reason for c in HARD_CRITERIA if getattr(b, c).label != "Pass"},
               hard_conditions={c: getattr(b, c).affected_conditions for c in HARD_CRITERIA if getattr(b, c).label != "Pass"},
               c2={"aligned_implicit": b.c2_aligned_implicit, "conflicting_implicit": b.c2_conflicting_implicit}, c8=b.c8,
               c5_reconciliation=b.c5_reconciliation, polarity_flag=b.polarity_flag, leakage_flag=b.leakage_flag, other_flags=b.other_flags,
               recommended_decision=b.recommended_decision, decision_reason=b.decision_reason, suggested_corrections=b.suggested_corrections)
    return row


def summarize_unit(u: dict[str, Any], judgments: list[dict[str, Any]], n_judges: int) -> dict[str, Any]:
    done = [x for x in judgments if x["decision"] is not None]
    decisions = {x["judge_id"]: x["decision"] for x in done}
    statuses = {x["c5_status"] for x in done}
    if len(done) < n_judges:
        compliance = "incomplete"
    elif statuses == {"match"}:
        compliance = "match"
    elif "mismatch" in statuses:
        compliance = "mismatch"
    else:
        compliance = "unclear"
    accept_all = len(done) == n_judges and n_judges >= 1 and all(d == "accept" for d in decisions.values())
    reasons = sorted({f"{x['judge_id']}: {r}" for x in done for r in x["reasons"]})
    return {"blind_id": u["blind_id"], "status": "provisional_accept" if accept_all else "needs_researcher_review",
            "fail_signal": any(d == "reject_suggested" for d in decisions.values()), "judge_decisions": decisions,
            "level_compliance": compliance, "judges_complete": len(done), "judges_expected": n_judges, "reasons": reasons,
            "note": "Unanimous judge acceptance is provisional only; it is not human validation.", "human_validated": False}


def _agree(values: list[Any]) -> tuple[bool, float]:
    pairs = list(combinations(values, 2))
    return len(set(values)) == 1, (sum(a == b for a, b in pairs) / len(pairs)) if pairs else 1.0


def agreement(per_unit: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    """逐准则与总体决定的原始一致率（仅含有 ≥2 个完成的 judge 的单元；不是有效性证明）。"""
    getters: dict[str, Callable[[dict[str, Any]], Any]] = {
        **{c: (lambda x, c=c: x["hard"][c]) for c in HARD_CRITERIA},
        "c5_aligned_class": lambda x: x["c5_classes"]["aligned"], "c5_conflicting_class": lambda x: x["c5_classes"]["conflicting"],
        "c5_status": lambda x: x["c5_status"], "c8": lambda x: x["c8"], "c2_aligned_implicit": lambda x: x["c2"]["aligned_implicit"],
        "c2_conflicting_implicit": lambda x: x["c2"]["conflicting_implicit"], "decision": lambda x: x["decision"]}
    out: dict[str, Any] = {}
    for name, get in getters.items():
        n, unanimous, pair_rates = 0, 0, []
        for js in per_unit.values():
            done = [x for x in js if x["decision"] is not None]
            if len(done) < 2:
                continue
            u_ok, pr = _agree([get(x) for x in done])
            n += 1
            unanimous += u_ok
            pair_rates.append(pr)
        out[name] = {"n_units": n, "unanimous": unanimous, "unanimous_rate": (unanimous / n) if n else None,
                     "mean_pairwise_agreement": (sum(pair_rates) / n) if n else None}
    return out


def aggregate(exp_dir: Path, cfg: PilotV2Config) -> dict[str, Any]:
    exp_dir = Path(exp_dir)
    judges = cfg.review.enabled_judges()
    units, groups = load_units(exp_dir), load_groups(exp_dir)
    recs = {j.judge_id: _load_records(exp_dir, j.judge_id) for j in judges}
    judgments, per_unit = [], defaultdict(list)
    for u in units:
        for j in judges:
            row = judge_judgment(u, j.judge_id, recs[j.judge_id])
            judgments.append(row)
            per_unit[u["blind_id"]].append(row)
    summaries = [summarize_unit(u, per_unit[u["blind_id"]], len(judges)) for u in units]
    group_rows = []
    for gid, g in groups.items():
        for j in judges:
            r = recs[j.judge_id].get((gid, "C", None))
            group_rows.append({"group_id": gid, "judge_id": j.judge_id, "output": r["output"] if r else None})
    rdir = review_dir(exp_dir)
    write_jsonl(rdir / "judgments.jsonl", judgments)
    write_jsonl(rdir / "unit_summary.jsonl", summaries)
    write_jsonl(rdir / "group_judgments.jsonl", group_rows)
    ag = agreement(per_unit)
    (rdir / "agreement.json").write_text(json.dumps({"note": "Raw agreement among judges; not evidence of validity.", "judges": [j.judge_id for j in judges],
                                                     "criteria": ag}, ensure_ascii=False, indent=1), encoding="utf-8")
    counts = Counter(s["status"] for s in summaries)
    return {"units": len(units), "status_counts": dict(counts), "fail_signals": sum(s["fail_signal"] for s in summaries),
            "level_compliance": dict(Counter(s["level_compliance"] for s in summaries))}


def write_blind_review_queue(exp_dir: Path) -> Path:
    """给研究者的待复核清单（仍然盲于生成方法：只显示 blind_id、故事、judge 的理由），不含映射。"""
    rdir = review_dir(exp_dir)
    units = {u["blind_id"]: u for u in load_units(exp_dir)}
    summ = read_jsonl(rdir / "unit_summary.jsonl")
    judgs = defaultdict(list)
    for r in read_jsonl(rdir / "judgments.jsonl"):
        judgs[r["blind_id"]].append(r)
    L = ["# 待研究者复核（盲于生成方法）", "", "- 仅显示盲化 ID；映射在 blind_map.json（复核完成前请不要打开）。judge 一致/不一致都不等于人工验证。", ""]
    for s in summ:
        if s["status"] == "provisional_accept":
            continue
        u = units[s["blind_id"]]
        L += [f"## {s['blind_id']}  ·  预定等级 {u['level']}  ·  level_compliance={s['level_compliance']}  ·  fail_signal={s['fail_signal']}", "",
              f"- 决定：{s['judge_decisions']}", *[f"- 原因：{r}" for r in s["reasons"]], "",
              f"- implicit aligned：{u['stories']['implicit_aligned']}", f"- implicit conflicting：{u['stories']['implicit_conflicting']}",
              f"- Q2：{u['questions']['q2']}  → 预定答案：{u['gold']['aligned']['q2']} ｜ {u['gold']['conflicting']['q2']}", ""]
        for x in judgs[s["blind_id"]]:
            L.append(f"  - **{x['judge_id']}**：盲判等级 {x['c5_classes']}；{x.get('decision_reason') or x['reasons']}")
        L.append("")
    path = rdir / "review_queue_blind.md"
    path.write_text("\n".join(L) + "\n", encoding="utf-8")
    return path
