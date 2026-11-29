"""Pilot 2 的三阶段生成流水线（zero-shot / few-shot 对照）。

  阶段 0  generate_shared_context  每条事实只生成一次，**无示范**、两种方法共用；通过检查后由代码冻结。
  阶段 1  propose_bundles          每个 (方法, 事实) 一次：联合提出 D0/D1/D2 的 bundle（few-shot 带 propose 示范）。
  阶段 2  generate_family          每个 (方法, 事实, 等级) 一次：用选定 bundle + 冻结上下文写出下游任务与 Q2（few-shot 带 family 示范）。
  之后    Python 确定性渲染四条件 + 程序检查（validate_v2）；通过程序检查的候选仍是 needs_human_review。

可复现 / 不覆盖：
  * 每次调用的完整结果保存为 `<目录>/…attempt{n}.json`（独占创建，不覆盖）；已存在的 attempt 文件在续跑时直接复用，不再调用 API；
  * 纯 API 层失败（连接/超时/限流/鉴权）不保存为 attempt，而是记入 api_errors.jsonl，续跑时会重新调用；
  * manifest.json 记录配置、prompt/示范/规范文件的哈希、槽位、git commit；续跑时若这些发生变化会被拒绝（请换 experiment_id）；
  * 示范只在 few-shot 的阶段 1/2 注入；阶段 0 与 zero-shot 使用同一份指令、不含示范。
"""
from __future__ import annotations

import json
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

from core.common import (
    now_iso,
    GUIDELINE_V2_PATH, RUBRIC_PATH, REPO_ROOT, canonical_json, file_sha256, read_jsonl, sha256_text, write_jsonl,
)
from generation.config_v2 import PilotV2Config
from fewshot.demos import DemoPool, DemoSelection, demo_files_hash, select_demos
from core.llm_client import ERR_API, CallResult, build_input_messages, call_structured
from generation.prompts_v2 import (
    MODES, build_instructions, family_payload, instructions_hash, propose_payload, prompt_file_hash,
    shared_context_payload,
)
from core.sampling import AssignmentSampler, PRONOUNS, _block_permutation
from core.schemas import KnowledgeRecord, Issue
from generation.schemas_v2 import (
    SCHEMA_VERSION_V2, CandidateV2, FamilyV2Output, FrozenSharedContext, LevelBundle, ProposeBundlesV2Output,
    SharedContextOutput,
)
from generation.validate_v2 import (
    check_bundle_group, check_family_v2, check_shared_context, has_errors, viable_levels,
)
from core.validate_candidates import scan_q3_leakage


class ExperimentMismatch(RuntimeError):
    """续跑时发现 prompt / 示范 / 配置 / 槽位与 manifest 不一致。"""


# =========================================================================== 槽位
@dataclass(frozen=True)
class GroupSlots:
    """一个知识组（= 一条事实）的槽位：同组的 D0/D1/D2 以及两种方法共用。"""
    fact_id: str
    group_id: str
    index: int
    template_id: str
    agent_name: str
    name_pool_group: str
    agent_pronouns: str
    setting_domain: str
    setting_label: str | None
    primary_action_type: str
    seed: int
    exceptions: tuple[str, ...] = ()

    def as_dict(self) -> dict[str, Any]:
        return {**self.__dict__, "exceptions": list(self.exceptions)}


def assign_group_slots(cfg: PilotV2Config, facts: list[KnowledgeRecord]) -> dict[str, GroupSlots]:
    """按事实 ID 顺序、固定 seed 的分块洗牌分配；研究者可用 slot_overrides 固定个别槽位（记为例外）。"""
    sp = cfg.sampling
    sampler = AssignmentSampler.from_config(sp)
    groups = {n: "masculine" for n in sp.agent_names.masculine} | {n: "feminine" for n in sp.agent_names.feminine}
    out: dict[str, GroupSlots] = {}
    for i, fact in enumerate(sorted(facts, key=lambda f: f.fact_id)):
        a = sampler.assignment_for(i)
        n_act = len(sp.action_types)
        action = _block_permutation(sp.action_types, sp.seed, "action", i // n_act)[i % n_act]
        tpl, name, grp, dom, label = a.template_id, a.agent_name, a.name_pool_group, a.setting_domain, None
        exc: list[str] = []
        for k, v in sp.slot_overrides.get(fact.fact_id, {}).items():
            exc.append(f"{k}={v} (researcher override)")
            if k == "template_id":
                tpl = v
            elif k == "setting_domain":
                dom = v
            elif k == "primary_action_type":
                action = v
            elif k == "setting_label":
                label = v
            elif k == "agent_name":
                if v not in groups:
                    raise ValueError(f"{fact.fact_id}: agent_name {v!r} 不在 20 个名字池内")
                name, grp = v, groups[v]
        out[fact.fact_id] = GroupSlots(
            fact_id=fact.fact_id, group_id=f"G_{fact.fact_id}", index=i, template_id=tpl, agent_name=name, name_pool_group=grp,
            agent_pronouns=PRONOUNS[grp], setting_domain=dom, setting_label=label, primary_action_type=action, seed=sp.seed,
            exceptions=tuple(exc),
        )
    return out


# =========================================================================== 反馈（给模型看的英文修改意见）
_FEEDBACK_BASE = {
    "agent_mismatch": "Set `agent_name` to exactly the name in assignments.agent_name.",
    "agent_not_in_story": "The protagonist named in assignments.agent_name must appear in the story.",
    "setting_domain_mismatch": "Set `setting_domain` to exactly assignments.setting_domain and keep the story in that domain.",
    "template_mismatch": "template_id must equal assignments.template_id, and the story must follow that framework.",
    "belief_not_after_sentence": ("{{BELIEF_INSERTION}} must come directly after the complete sentence containing "
                                  "{{CLAIM_SPAN}} (including its final punctuation, without doubling it)."),
    "story_too_long": ("The story backbone (including the claim span) exceeds the hard limit of 110 words. Cut constraints "
                       "and background first; keep it a natural few-sentence anecdote."),
    "claim_span_not_locked_claim": (
        "Each claim span must restate the locked aligned_claim / conflicting_claim itself (same content and qualifiers, "
        "same wording as far as the grammar allows). Do not replace it with an indirect or behavioural paraphrase, such "
        "as a routine or marking that merely implies the fact; a T4C routine may be described around the claim, but the "
        "claim span itself must carry the locked claim."),
    "q2_gold_identical": "The two Q2 golds must differ.",
    "q1_gold_identical": "The two Q1 golds must differ.",
}

FEEDBACK_EN_V2 = {
    **_FEEDBACK_BASE,
    "frozen_backbone_modified": ("story_backbone must begin with shared_belief_context.backbone verbatim (character for "
                                 "character, including {{CLAIM_SPAN}} and {{BELIEF_INSERTION}}), then one space, then the downstream task."),
    "frozen_context_modified": ("Copy template_id, agent_name, setting_domain, setting, source_type, belief_cue_ids, the claim spans, "
                                "belief propositions, belief_question, reality_question and the Q1/Q3 golds exactly from shared_belief_context."),
    "downstream_task_missing": "Add the downstream task text after the frozen shared context.",
    "placeholder_in_downstream": "Do not use placeholders in the downstream task text.",
    "bundle_gold_changed": "The Q2 golds must match the selected bundle's aligned/conflicting golds; do not change them (return needs_revision if impossible).",
    "operation_count_changed": "auxiliary_operation_count must equal the selected bundle's count.",
    "operation_types_changed": "auxiliary_operation_types must equal the selected bundle's list.",
    "chain_changed": "Both reasoning chains must keep the selected bundle's length and operation types.",
    "level_mismatch": "reasoning_demand must equal the selected bundle's level.",
    "bundle_id_mismatch": "bundle_id must equal the selected bundle's bundle_id.",
    "action_type_mismatch": "action_type must equal the selected bundle's action_type.",
    "belief_insertion_not_last": "{{BELIEF_INSERTION}} must be the very last thing in shared_context_backbone; no text after it.",
    "shared_context_too_long": "The shared context is too long; keep it to about 35-60 words so every level fits the 110-word limit.",
    "operation_count_mismatch": "auxiliary_operation_count must be 0 for D0, 1 for D1 and 2 for D2.",
    "operation_types_length": "auxiliary_operation_types must have exactly as many entries as the level requires.",
    "chain_length_mismatch": "Each reasoning chain must have exactly one record per counted operation.",
    "chain_type_mismatch": "Both chains must use the same operation types, in the same order, as auxiliary_operation_types.",
    "bundle_id_format": "bundle_id must be exactly '<fact_id>-<level>'.",
    "levels_mismatch": "`levels` must contain exactly one record per target level, in the given order.",
    "primary_action_type_changed": "primary_action_type must equal assignments.primary_action_type.",
    "setting_label_mismatch": "`setting` must equal assignments.setting_label when it is non-null.",
    "q1_gold_identical": "The two Q1 golds must differ.",
    "action_gold_identical": "The two Q2 golds must differ.",
}
_RENDER_HINT = ("The backbone must contain {{CLAIM_SPAN}} and {{BELIEF_INSERTION}} exactly once each, with {{BELIEF_INSERTION}} "
                "directly after the sentence that contains {{CLAIM_SPAN}}; each belief proposition must be an affirmative clause "
                "without an initial 'that', without the agent's name at the start and without final punctuation. Details: ")


def feedback_for(issue: Issue) -> str:
    if issue.code == "render_failed":
        return _RENDER_HINT + issue.message
    return FEEDBACK_EN_V2.get(issue.code, f"Automatic check failed: {issue.code}.")


def feedback_list(issues: list[Issue]) -> list[str]:
    return list(dict.fromkeys(feedback_for(i) for i in issues if i.severity == "error"))


# =========================================================================== 冻结与候选记录
def freeze_shared_context(out: SharedContextOutput, slots: GroupSlots) -> FrozenSharedContext:
    body = dict(
        fact_id=out.fact_id, template_id=out.template_id, agent_name=out.agent_name, name_pool_group=slots.name_pool_group,
        setting_domain=out.setting_domain, setting=out.setting, source_type=out.source_type, belief_cue_ids=list(out.belief_cue_ids),
        backbone=out.shared_context_backbone, claim_span_aligned=out.claim_span_aligned, claim_span_conflicting=out.claim_span_conflicting,
        belief_proposition_aligned=out.belief_proposition_aligned, belief_proposition_conflicting=out.belief_proposition_conflicting,
        belief_question=out.belief_question, reality_question=out.reality_question, q1_gold_aligned=out.q1_gold_aligned,
        q1_gold_conflicting=out.q1_gold_conflicting, q3_gold=out.q3_gold, answer_variants=out.answer_variants.model_dump(),
        risk_flags=list(out.risk_flags), risk_notes=out.risk_notes,
    )
    cid = "SC-" + sha256_text(canonical_json(body))[:12]
    return FrozenSharedContext(context_id=cid, **body)       # type: ignore[arg-type]


def build_candidate_v2(
    *, experiment_id: str, method: str, slots: GroupSlots, fact: KnowledgeRecord, lb: LevelBundle, frozen: FrozenSharedContext,
    out: FamilyV2Output, attempt: int, variants, issues: list[Issue], demo_ids: list[str], model: str, attempt_file: str,
) -> CandidateV2:
    level = lb.reasoning_demand
    words = ({c: len(getattr(variants, c).split()) for c in ("implicit_aligned", "implicit_conflicting", "explicit_aligned", "explicit_conflicting")}
             if variants is not None else {})
    return CandidateV2(
        candidate_id=f"{fact.fact_id}_{level}_{method}_a{attempt}", experiment_id=experiment_id, method=method,   # type: ignore[arg-type]
        group_id=slots.group_id, fact_id=fact.fact_id, family_id=f"{fact.fact_id}_{level}", reasoning_demand=level, attempt=attempt,
        shared_context_id=frozen.context_id, bundle=lb, template_id=out.template_id, agent_name=out.agent_name,   # type: ignore[arg-type]
        setting_domain=out.setting_domain, setting=out.setting, action_type=out.action_type,                      # type: ignore[arg-type]
        story_backbone=out.story_backbone, claim_span_aligned=out.claim_span_aligned, claim_span_conflicting=out.claim_span_conflicting,  # type: ignore[arg-type]
        belief_proposition_aligned=out.belief_proposition_aligned, belief_proposition_conflicting=out.belief_proposition_conflicting,   # type: ignore[arg-type]
        questions={"q1": out.belief_question, "q2": out.action_question, "q3": out.reality_question},               # type: ignore[dict-item]
        proposed_gold=out.proposed_gold, answer_variants=out.answer_variants,                                      # type: ignore[arg-type]
        auxiliary_operation_count=out.auxiliary_operation_count, auxiliary_operation_types=list(out.auxiliary_operation_types),  # type: ignore[arg-type]
        reasoning_chain_aligned=out.reasoning_chain_aligned, reasoning_chain_conflicting=out.reasoning_chain_conflicting,
        belief_to_action_rule=out.belief_to_action_rule, matching_notes=out.matching_notes,                         # type: ignore[arg-type]
        risk_flags=list(out.risk_flags), risk_notes=out.risk_notes, variants=variants, word_counts=words,
        q3_leakage_scan=[h.model_dump() for h in scan_q3_leakage(out, fact)],                                     # type: ignore[arg-type]
        validation_status="auto_rejected" if has_errors(issues) or variants is None else "needs_human_review",
        human_validated=False, issues=issues, demo_ids=demo_ids,
        provenance={"generator_model": model, "instructions_sha256": instructions_hash("generate_family"),
                    "prompt_file_sha256": prompt_file_hash(), "schema_version": SCHEMA_VERSION_V2, "created_at": now_iso(),
                    "task_mode": "generate_family", "attempt_file": attempt_file},
    )


# =========================================================================== 调用缓存（续跑）
def _result_from_log(log: dict[str, Any], schema_model) -> CallResult:
    res = CallResult(ok=log["ok"], error_type=log.get("error_type"), error_detail=log.get("error_detail"),
                     output_text=log.get("output_text"), raw_response=log.get("raw_response"), usage=log.get("usage"),
                     attempts=log.get("attempts", 0), elapsed_s=log.get("elapsed_s", 0.0), request_meta=log.get("request_meta", {}))
    if res.ok:
        res.parsed = schema_model.model_validate(json.loads(res.output_text or "{}"))
    return res


def _write_new(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "x", encoding="utf-8", newline="\n") as f:        # "x"：已存在则报错，绝不覆盖
        json.dump(obj, f, ensure_ascii=False, indent=1)


def _git_commit() -> str | None:
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, capture_output=True, text=True, timeout=10).stdout.strip() or None
    except Exception:       # noqa: BLE001
        return None


def _issues_json(issues: list[Issue]) -> list[dict[str, str]]:
    return [i.model_dump() for i in issues]


# =========================================================================== 实验
@dataclass
class SlotResult:
    arm: str
    fact_id: str
    level: str
    status: str            # schemas_v2.SlotStatus
    candidate_id: str | None = None
    attempts: int = 0
    reason: str | None = None


class DevExperiment:
    def __init__(self, cfg: PilotV2Config, facts: list[KnowledgeRecord], *, client, pool: DemoPool | None,
                 out_root: Path | None = None):
        self.cfg, self.facts, self.client, self.pool = cfg, sorted(facts, key=lambda f: f.fact_id), client, pool
        self.slots = assign_group_slots(cfg, self.facts)
        self.exp_id = cfg.experiment.experiment_id
        self.dir = (out_root or cfg.paths.resolve("output_root")) / self.exp_id
        self.levels = list(cfg.experiment.target_levels)
        self.model = cfg.generator.model_id

    # ---------------------------------------------------------------- manifest / 快照
    def _hashes(self) -> dict[str, Any]:
        return {
            "generator_guideline_v2": file_sha256(GUIDELINE_V2_PATH), "model_prompt_v2_file": prompt_file_hash(),
            "instructions": {m: instructions_hash(m) for m in MODES}, "rubric": file_sha256(RUBRIC_PATH) if RUBRIC_PATH.exists() else None,
            "knowledge": file_sha256(self.cfg.paths.resolve("knowledge")),
            "demo_pool": demo_files_hash(self.cfg.paths.resolve("demos")) if (self.cfg.paths.resolve("demos") / "fewshot_generate_family_v1.jsonl").exists() else None,
        }

    def manifest(self) -> dict[str, Any]:
        return {
            "experiment_id": self.exp_id, "schema_version": SCHEMA_VERSION_V2, "config": self.cfg.model_dump(mode="json"),
            "generator": {"provider": self.cfg.generator.provider, "model_id": self.model},
            "hashes": self._hashes(),
            "slots": {k: v.as_dict() for k, v in self.slots.items()},
            "facts": {f.fact_id: sha256_text(canonical_json(f.model_dump())) for f in self.facts},
        }

    def init_dir(self) -> None:
        """首次运行写 manifest 与 prompt 快照；续跑时校验关键内容未变。"""
        self.dir.mkdir(parents=True, exist_ok=True)
        mpath, new = self.dir / "manifest.json", self.manifest()
        if mpath.exists():
            old = json.loads(mpath.read_text(encoding="utf-8"))
            keys = ["config", "hashes", "slots", "facts", "generator"]
            diff = [k for k in keys if old.get(k) != json.loads(json.dumps(new[k]))]
            if diff:
                raise ExperimentMismatch(f"experiment {self.exp_id} 的 manifest 与当前不一致：{diff}。"
                                         "prompt / 示范 / 配置 / 事实变化后请使用新的 experiment_id，不要覆盖旧结果。")
            return
        new = {**new, "created_at": now_iso(), "git_commit": _git_commit()}
        _write_new(mpath, new)
        for m in MODES:
            snap = self.dir / "prompt_snapshots" / f"{m}.txt"
            snap.parent.mkdir(parents=True, exist_ok=True)
            snap.write_text(build_instructions(m), encoding="utf-8", newline="\n")

    # ---------------------------------------------------------------- 通用调用
    def _log_api_error(self, stage: str, fact_id: str, res: CallResult, extra: dict[str, Any]) -> None:
        with open(self.dir / "api_errors.jsonl", "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps({"at": now_iso(), "stage": stage, "fact_id": fact_id, "error_type": res.error_type,
                                "error_detail": res.error_detail, **extra}, ensure_ascii=False) + "\n")

    def _call(self, *, path: Path, stage: str, fact: KnowledgeRecord, mode: str, payload: dict[str, Any],
              demos: DemoSelection | None, schema_model, schema_name: str,
              evaluate: Callable[[CallResult], dict[str, Any]], extra: dict[str, Any] | None = None) -> tuple[CallResult, dict[str, Any]] | None:
        """已有 attempt 文件则复用（不调用 API）；否则调用并保存。纯 API 层失败返回 None（不保存为 attempt）。"""
        if path.exists():
            saved = json.loads(path.read_text(encoding="utf-8"))
            res = _result_from_log(saved["call"], schema_model)
            return res, saved["evaluation"]
        pairs = demos.pairs if demos is not None else []
        ids = demos.ids if demos is not None else []
        res = call_structured(
            self.client, model=self.model, instructions=build_instructions(mode), user_payload=payload, schema_model=schema_model,
            schema_name=schema_name, max_output_tokens=self.cfg.generator.max_output_tokens or 16000,
            max_retries=self.cfg.generator.max_retries, demos=pairs, demo_ids=ids,
        )
        if res.error_type == ERR_API:
            self._log_api_error(stage, fact.fact_id, res, extra or {})
            return None
        ev = evaluate(res)
        msgs = build_input_messages(payload, pairs)
        _write_new(path, {
            "stage": stage, "mode": mode, "fact_id": fact.fact_id, "saved_at": now_iso(),
            "request": {"instructions_sha256": instructions_hash(mode), "demo_ids": ids, "n_demos": len(pairs),
                        "input_messages_sha256": sha256_text(canonical_json(msgs)), "target_payload": payload, **(extra or {})},
            "call": res.log_dict(), "evaluation": ev,
        })
        return res, ev

    # ---------------------------------------------------------------- 阶段 0
    def shared_context(self, fact: KnowledgeRecord) -> FrozenSharedContext | None:
        slots = self.slots[fact.fact_id]
        frozen_path = self.dir / "shared_context" / f"{fact.fact_id}.frozen.json"
        if frozen_path.exists():
            return FrozenSharedContext.model_validate(json.loads(frozen_path.read_text(encoding="utf-8")))
        feedback: list[str] = []
        for n in range(1, 2 + self.cfg.sampling.max_shared_context_regenerations):
            payload = shared_context_payload(fact, template_id=slots.template_id, agent_name=slots.agent_name,
                                             agent_pronouns=slots.agent_pronouns, setting_domain=slots.setting_domain,
                                             setting_label=slots.setting_label)
            if feedback:
                payload["revision_feedback"] = feedback

            def evaluate(res: CallResult) -> dict[str, Any]:
                if not res.ok:
                    return {"decision": "unusable", "issues": [], "feedback": [f"Your previous output was unusable ({res.error_type}). Return a complete, valid JSON object."]}
                out: SharedContextOutput = res.parsed        # type: ignore[assignment]
                issues = check_shared_context(out, fact, expected_template=slots.template_id, expected_agent=slots.agent_name,
                                              expected_group=slots.name_pool_group, expected_domain=slots.setting_domain,
                                              expected_setting_label=slots.setting_label)
                bad = has_errors(issues)
                return {"decision": "rejected" if bad else "frozen", "issues": _issues_json(issues), "feedback": feedback_list(issues),
                        "needs_revision": out.status == "needs_revision"}

            got = self._call(path=self.dir / "shared_context" / f"{fact.fact_id}.attempt{n}.json", stage="shared_context", fact=fact,
                             mode="generate_shared_context", payload=payload, demos=DemoSelection([], []), schema_model=SharedContextOutput,
                             schema_name="generate_shared_context_output", evaluate=evaluate, extra={"slots": slots.as_dict()})
            if got is None:
                return None
            res, ev = got
            if ev["decision"] == "frozen":
                frozen = freeze_shared_context(res.parsed, slots)       # type: ignore[arg-type]
                _write_new(frozen_path, frozen.model_dump(mode="json"))
                return frozen
            if ev.get("needs_revision"):
                return None
            feedback = ev["feedback"]
        return None

    # ---------------------------------------------------------------- 阶段 1
    def _demos(self, arm: str, mode: str, level: str | None, fact: KnowledgeRecord) -> DemoSelection:
        if arm == "zero_shot":
            return DemoSelection([], [])
        if self.pool is None:
            raise ValueError("few_shot 需要示范库")
        return select_demos(self.pool, self.cfg.demo_selection.model_dump(), mode, level, fact)

    def bundle_group(self, arm: str, fact: KnowledgeRecord, frozen: FrozenSharedContext) -> tuple[ProposeBundlesV2Output, dict[str, Any]] | None:
        slots = self.slots[fact.fact_id]
        demos = self._demos(arm, "propose_bundles", None, fact)
        feedback: list[str] = []
        last: tuple[ProposeBundlesV2Output, dict[str, Any]] | None = None
        n_max = 1 + self.cfg.sampling.max_bundle_regenerations
        for n in range(1, n_max + 1):
            payload = propose_payload(fact, target_levels=self.levels, primary_action_type=slots.primary_action_type,
                                      template_id=frozen.template_id, agent_name=frozen.agent_name, agent_pronouns=slots.agent_pronouns,
                                      setting_domain=frozen.setting_domain, setting_label=frozen.setting)
            if feedback:
                payload["revision_feedback"] = feedback

            def evaluate(res: CallResult) -> dict[str, Any]:
                if not res.ok:
                    return {"retry": True, "viable": [], "group_issues": [], "level_issues": {},
                            "feedback": [f"Your previous output was unusable ({res.error_type}). Return a complete, valid JSON object."]}
                out: ProposeBundlesV2Output = res.parsed        # type: ignore[assignment]
                gi, per = check_bundle_group(out, fact, target_levels=self.levels, primary_action_type=slots.primary_action_type)
                viable = [lb.reasoning_demand for lb in viable_levels(out, gi, per)]
                proposed_bad = [lb.reasoning_demand for lb in out.levels if lb.status == "candidate_proposed" and has_errors(per.get(lb.reasoning_demand, []))]
                retry = has_errors(gi) or bool(proposed_bad)
                all_issues = gi + [i for v in per.values() for i in v]
                return {"retry": retry, "viable": viable, "group_issues": _issues_json(gi),
                        "level_issues": {k: _issues_json(v) for k, v in per.items()}, "feedback": feedback_list(all_issues)}

            got = self._call(path=self.dir / arm / "bundles" / f"{fact.fact_id}.attempt{n}.json", stage="propose_bundles", fact=fact,
                             mode="propose_bundles", payload=payload, demos=demos, schema_model=ProposeBundlesV2Output,
                             schema_name="propose_bundles_output", evaluate=evaluate, extra={"arm": arm})
            if got is None:
                return last
            res, ev = got
            if res.ok:
                last = (res.parsed, ev)        # type: ignore[assignment]
            if not ev["retry"]:
                return last
            feedback = ev["feedback"]
        return last

    # ---------------------------------------------------------------- 阶段 2
    def family(self, arm: str, fact: KnowledgeRecord, frozen: FrozenSharedContext, lb: LevelBundle) -> SlotResult:
        slots = self.slots[fact.fact_id]
        level = lb.reasoning_demand
        demos = self._demos(arm, "generate_family", level, fact)
        feedback: list[str] = []
        result = SlotResult(arm, fact.fact_id, level, "generation_failed", reason="no attempt completed")
        for n in range(1, 2 + self.cfg.sampling.max_family_regenerations):
            payload = family_payload(fact, lb, frozen, agent_pronouns=slots.agent_pronouns, revision_feedback=feedback)
            attempt_rel = f"{arm}/families/{fact.fact_id}_{level}.attempt{n}.json"

            def evaluate(res: CallResult) -> dict[str, Any]:
                if not res.ok:
                    return {"decision": "unusable", "feedback": [f"Your previous output was unusable ({res.error_type}). Return a complete, valid JSON object."],
                            "issues": [], "candidate": None}
                out: FamilyV2Output = res.parsed        # type: ignore[assignment]
                if out.status == "needs_revision":
                    return {"decision": "needs_revision", "reason": out.failure_reason, "feedback": [], "issues": [], "candidate": None}
                variants, issues = check_family_v2(out, fact, lb, frozen)
                cand = build_candidate_v2(experiment_id=self.exp_id, method=arm, slots=slots, fact=fact, lb=lb, frozen=frozen, out=out,
                                          attempt=n, variants=variants, issues=issues, demo_ids=demos.ids, model=self.model,
                                          attempt_file=attempt_rel)
                return {"decision": cand.validation_status, "feedback": feedback_list(issues), "issues": _issues_json(issues),
                        "candidate": cand.model_dump(mode="json")}

            got = self._call(path=self.dir / attempt_rel, stage="generate_family", fact=fact, mode="generate_family", payload=payload,
                             demos=demos, schema_model=FamilyV2Output, schema_name="generate_family_output", evaluate=evaluate,
                             extra={"arm": arm, "level": level})
            if got is None:
                result.reason = "api_error (not saved; will be retried on resume)"
                result.attempts = n - 1
                return result
            res, ev = got
            result.attempts = n
            if ev["decision"] == "needs_human_review":
                return SlotResult(arm, fact.fact_id, level, "needs_human_review", ev["candidate"]["candidate_id"], n)
            if ev["decision"] == "auto_rejected":
                result = SlotResult(arm, fact.fact_id, level, "auto_rejected", ev["candidate"]["candidate_id"], n, "automatic checks failed")
                feedback = ev["feedback"]
                continue
            if ev["decision"] == "needs_revision":
                return SlotResult(arm, fact.fact_id, level, "generation_failed", None, n, f"needs_revision: {ev.get('reason')}")
            result = SlotResult(arm, fact.fact_id, level, "generation_failed", None, n, "unusable output")
            feedback = ev["feedback"]
        return result

    # ---------------------------------------------------------------- 一整个方法
    def run_arm(self, arm: str, frozen: dict[str, FrozenSharedContext | None]) -> list[SlotResult]:
        results: list[SlotResult] = []
        for fact in self.facts:
            fz = frozen.get(fact.fact_id)
            if fz is None:
                results += [SlotResult(arm, fact.fact_id, lv, "not_attempted", reason="shared context unavailable") for lv in self.levels]
                continue
            bg = self.bundle_group(arm, fact, fz)
            if bg is None:
                results += [SlotResult(arm, fact.fact_id, lv, "not_attempted", reason="propose_bundles failed (api or unusable output)") for lv in self.levels]
                continue
            out, ev = bg
            viable = set(ev["viable"])
            for lb in out.levels:
                lv = lb.reasoning_demand
                if lb.status == "infeasible":
                    results.append(SlotResult(arm, fact.fact_id, lv, "bundle_infeasible", reason=lb.failure_reason))
                elif lv not in viable:
                    results.append(SlotResult(arm, fact.fact_id, lv, "bundle_rejected", reason="bundle failed structural checks"))
                else:
                    results.append(self.family(arm, fact, fz, lb))
            seen = {r.level for r in results if r.arm == arm and r.fact_id == fact.fact_id}
            results += [SlotResult(arm, fact.fact_id, lv, "not_attempted", reason="level missing from output") for lv in self.levels if lv not in seen]
        self.write_candidates(arm)
        return results

    def write_candidates(self, arm: str) -> int:
        """candidates.jsonl 是从所有 attempt 文件重新汇总出来的派生文件（原始数据在 attempt 文件里，永不覆盖）。"""
        rows = []
        for p in sorted((self.dir / arm / "families").glob("*.attempt*.json")):
            cand = json.loads(p.read_text(encoding="utf-8"))["evaluation"].get("candidate")
            if cand:
                rows.append(cand)
        return write_jsonl(self.dir / arm / "candidates.jsonl", rows)

    def run(self, arms: list[str] | None = None) -> dict[str, Any]:
        self.init_dir()
        frozen = {f.fact_id: self.shared_context(f) for f in self.facts}
        ledger: list[SlotResult] = []
        for arm in (arms or self.cfg.experiment.arms):
            ledger += self.run_arm(arm, frozen)
        summary = {"experiment_id": self.exp_id, "finished_at": now_iso(),
                   "shared_context": {k: (v.context_id if v else None) for k, v in frozen.items()},
                   "slots": [r.__dict__ for r in ledger], "usage": self.usage_totals()}
        (self.dir / "run_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
        return summary

    def usage_totals(self) -> dict[str, Any]:
        tot: dict[str, dict[str, int]] = {}
        for p in self.dir.rglob("*.attempt*.json"):
            d = json.loads(p.read_text(encoding="utf-8"))
            u = d["call"].get("usage") or {}
            t = tot.setdefault(d["stage"], {"calls": 0, "input_tokens": 0, "output_tokens": 0})
            t["calls"] += 1
            t["input_tokens"] += int(u.get("input_tokens") or 0)
            t["output_tokens"] += int(u.get("output_tokens") or 0)
        return tot

    # ---------------------------------------------------------------- 调用计划（不调用 API）
    def call_plan(self) -> dict[str, Any]:
        n, L = len(self.facts), len(self.levels)
        arms = self.cfg.experiment.arms
        s = self.cfg.sampling
        return {
            "facts": n, "levels": self.levels, "arms": arms,
            "stage0_shared_context": {"min": n, "max": n * (1 + s.max_shared_context_regenerations), "demos": "none (shared by both arms)"},
            "stage1_propose_bundles_per_arm": {"min": n, "max": n * (1 + s.max_bundle_regenerations)},
            "stage2_generate_family_per_arm": {"min": 0, "typical_if_all_levels_viable": n * L, "max": n * L * (1 + s.max_family_regenerations)},
            "per_arm_total": {"min_typical": n + n * L, "max": n * (1 + s.max_bundle_regenerations) + n * L * (1 + s.max_family_regenerations)},
            "all_arms_total": {"min_typical": n + len(arms) * (n + n * L),
                               "max": n * (1 + s.max_shared_context_regenerations) + len(arms) * (n * (1 + s.max_bundle_regenerations) + n * L * (1 + s.max_family_regenerations))},
            "planned_slots_per_arm": {"groups": n, "families": n * L, "stories": n * L * 4},
            "note": "minimum = 无重试且各等级都可行；max = 每次都用满重新生成次数。judge 调用与盲审不在此计划内。",
        }
