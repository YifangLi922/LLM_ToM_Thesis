"""Pilot 2 开发试验入口：4 条开发事实的 zero-shot vs few-shot 造题（阶段 0 共享上下文 → 阶段 1 bundle → 阶段 2 family）。

默认**不调用 API**。真实调用必须显式加 `run --execute`；示范来自导出的 projection 文件（只含研究者 approved 的等级）。

    python src/run_development.py check                       # 校验配置、开发知识、示范库（不花钱）
    python src/run_development.py plan                        # 槽位分配、调用计划、将发送的指令哈希（不花钱）
    python src/run_development.py show-request --stage propose --fact K31 --arm few_shot
    python src/run_development.py show-request --stage shared --fact K31
    python src/run_development.py run --execute               # 真实运行（花钱；需先得到研究者确认）
    python src/run_development.py run --execute --arms few_shot
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter

from generation.config_v2 import load_config_v2
from fewshot.demos import DemoError, DemoPool
from core.llm_client import build_input_messages, make_client
from generation.pipeline_v2 import DevExperiment, ExperimentMismatch
from generation.prompts_v2 import build_instructions, instructions_hash, propose_payload, shared_context_payload
from core.validate_knowledge import KnowledgeValidationError, load_knowledge
from generation.validate_v2 import check_knowledge_v2


def _load():
    cfg = load_config_v2()
    facts = load_knowledge(cfg.paths.resolve("knowledge"), strict=False, expected_n=None, expected_category_counts=None)
    demo_dir = cfg.paths.resolve("demos")
    pool = DemoPool.load(demo_dir) if (demo_dir / "fewshot_generate_family_v1.jsonl").exists() else None
    return cfg, facts, pool


def cmd_check(args) -> int:
    cfg, facts, pool = _load()
    issues = check_knowledge_v2(facts, [pool.fact(d) for d in pool.demo_ids] if pool else [], expect_one_per_category=len(facts) == 4)
    print(f"配置 OK：experiment_id={cfg.experiment.experiment_id}，generator={cfg.generator.model_id}，arms={cfg.experiment.arms}")
    print(f"开发知识 {len(facts)} 条：", {f.fact_id: f.knowledge_category for f in facts})
    for i in issues:
        print(f"  [{i.severity}] {i.code}: {i.message}")
    if pool:
        for d in pool.demo_ids:
            print(f"示范 {d}（{pool.fact(d).fact_id}）: approved 等级 {pool.usable_levels(d)}")
    return 1 if any(i.severity == "error" for i in issues) else 0


def cmd_plan(args) -> int:
    cfg, facts, pool = _load()
    exp = DevExperiment(cfg, facts, client=None, pool=pool)
    print(f"experiment_id: {exp.exp_id}   输出目录: {exp.dir}")
    print("\n槽位（同一事实的 D0/D1/D2 与两种方法共用；seed =", cfg.sampling.seed, "）：")
    for s in exp.slots.values():
        print(f"  {s.fact_id}: template={s.template_id} agent={s.agent_name}({s.name_pool_group}) domain={s.setting_domain} "
              f"primary_action={s.primary_action_type}" + (f"  例外={list(s.exceptions)}" if s.exceptions else ""))
    print("\n调用计划：")
    print(json.dumps(exp.call_plan(), ensure_ascii=False, indent=2))
    print("\n将发送的指令哈希（两种方法完全相同；示范只出现在 few-shot 的消息里）：")
    for m in ("generate_shared_context", "propose_bundles", "generate_family"):
        print(f"  {m}: {instructions_hash(m)[:16]}…")
    print("\n示范选择（事先冻结的规则；真实运行只注入 approved 等级）：", json.dumps(cfg.demo_selection.model_dump(), ensure_ascii=False))
    if pool:
        bad = []
        for lv in cfg.experiment.target_levels:
            for d in cfg.demo_selection.generate_family[lv]:
                if lv not in pool.usable_levels(d):
                    bad.append(f"{d}-{lv}")
        for d in cfg.demo_selection.propose_bundles:
            if d not in pool.demo_ids:
                bad.append(f"{d}(propose)")
        print("\n示范选择检查：" + ("全部在 approved 的 projection 里。" if not bad else f"这些选择不在 projection 里，few-shot 运行会被拒绝：{bad}"))
    return 0


def cmd_show(args) -> int:
    cfg, facts, pool = _load()
    fact = next((f for f in facts if f.fact_id == args.fact), None)
    if fact is None:
        print("未知事实", args.fact)
        return 1
    exp = DevExperiment(cfg, facts, client=None, pool=pool)
    s = exp.slots[fact.fact_id]
    mode = {"shared": "generate_shared_context", "propose": "propose_bundles", "family": "generate_family"}[args.stage]
    demos: list = []
    ids: list[str] = []
    if args.stage == "shared":
        payload = shared_context_payload(fact, template_id=s.template_id, agent_name=s.agent_name, agent_pronouns=s.agent_pronouns,
                                         setting_domain=s.setting_domain, setting_label=s.setting_label)
    elif args.stage == "propose":
        payload = propose_payload(fact, target_levels=exp.levels, primary_action_type=s.primary_action_type, template_id=s.template_id,
                                  agent_name=s.agent_name, agent_pronouns=s.agent_pronouns, setting_domain=s.setting_domain,
                                  setting_label="<setting chosen by the frozen shared context>")
        sel = exp._demos(args.arm, mode, None, fact)
        demos, ids = sel.pairs, sel.ids
    else:
        payload = {"task_mode": "generate_family", "fact_record": "<locked fact>", "selected_bundle": f"<bundle for {args.level} from stage 1>",
                   "shared_belief_context": "<frozen shared context from stage 0>", "assignments": "<...>", "revision_feedback": []}
        sel = exp._demos(args.arm, mode, args.level, fact)
        demos, ids = sel.pairs, sel.ids
    print(f"mode={mode} arm={args.arm if args.stage != 'shared' else '(shared by both arms)'}  示范={ids}")
    print("=" * 30, "INSTRUCTIONS (sha256 %s...)" % instructions_hash(mode)[:12], "=" * 30)
    print(build_instructions(mode))
    print("=" * 30, "INPUT MESSAGES", "=" * 30)
    msgs = build_input_messages(payload, demos)
    for i, m in enumerate(msgs):
        print(f"--- role={m['role']} ({len(m['content'])} chars) ---")
        last = i == len(msgs) - 1
        print(m["content"] if (args.full or last) else m["content"][:600] + " ...")
    return 0


def cmd_run(args) -> int:
    if not args.execute:
        print("未加 --execute：只做 plan，不调用 API。")
        return cmd_plan(args)
    cfg, facts, pool = _load()
    unsigned = [f.fact_id for f in facts if f.fact_status != "researcher_signed_off"]
    if unsigned and not args.allow_unsigned:
        print(f"拒绝真实调用：这些事实还没有被研究者锁定（fact_status 不是 researcher_signed_off）：{unsigned}。"
              "核实后把知识文件里的 fact_status 改为 researcher_signed_off；仅调试时可加 --allow-unsigned。")
        return 1
    arms = args.arms or cfg.experiment.arms
    if "few_shot" in arms and pool is None:
        print("few_shot 需要示范 projection，请先运行 build_fewshot_demos.py")
        return 1
    exp = DevExperiment(cfg, facts, client=make_client(), pool=pool)
    try:
        summary = exp.run(arms)
    except (ExperimentMismatch, DemoError) as e:
        print("拒绝运行：", e)
        return 1
    print(json.dumps({k: summary[k] for k in ("experiment_id", "usage")}, ensure_ascii=False, indent=1))
    print(Counter((r["arm"], r["level"], r["status"]) for r in summary["slots"]))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    sub.add_parser("plan")
    sp = sub.add_parser("show-request")
    sp.add_argument("--stage", choices=["shared", "propose", "family"], required=True)
    sp.add_argument("--fact", required=True)
    sp.add_argument("--arm", choices=["zero_shot", "few_shot"], default="few_shot")
    sp.add_argument("--level", choices=["D0", "D1", "D2"], default="D1")
    sp.add_argument("--full", action="store_true")
    rp = sub.add_parser("run")
    rp.add_argument("--execute", action="store_true", help="真实调用 API（花钱）")
    rp.add_argument("--arms", nargs="+", choices=["zero_shot", "few_shot"])
    rp.add_argument("--allow-unsigned", action="store_true", help="仅调试：允许使用尚未锁定（未签署）的事实")
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        return {"check": cmd_check, "plan": cmd_plan, "show-request": cmd_show, "run": cmd_run}[args.cmd](args)
    except (KnowledgeValidationError, DemoError) as e:
        print("失败：", e)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
