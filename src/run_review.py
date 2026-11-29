"""材料验证（盲审）入口。默认**不调用 API**；真实调用必须显式加 `run --execute`。

    python src/run_review.py prepare                  # 选出待审候选、分配盲化 ID、写 blind_map.json（不花钱）
    python src/run_review.py plan                     # judge 调用次数、各 judge 的密钥是否已设置（不花钱）
    python src/run_review.py run --execute            # 真实调用各 judge（花钱；可续跑，已保存的调用不会重复）
    python src/run_review.py aggregate                # 规则决定 + 一致率 + 盲化的研究者复核清单（不花钱）
    python src/run_review.py report                   # 揭盲，生成 zero-shot vs few-shot 对比报告（不花钱）

目录：datasets/generation_v2/<experiment_id>/review/ （records/ 逐次调用；judgments.jsonl；unit_summary.jsonl；agreement.json；report/ …）
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from generation.config_v2 import load_config_v2
from fewshot.demos import DemoPool
from review.review_pipeline import ReviewMismatch, Runner, aggregate, call_plan, prepare, write_blind_review_queue
from review.review_report import build_report, build_story_sheet
from core.validate_knowledge import load_knowledge


def _ctx(args):
    cfg = load_config_v2()
    facts = load_knowledge(cfg.paths.resolve("knowledge"), strict=False, expected_n=None, expected_category_counts=None)
    exp_dir = Path(args.exp_dir) if args.exp_dir else cfg.paths.resolve("output_root") / cfg.experiment.experiment_id
    return cfg, facts, exp_dir


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--exp-dir", help="实验目录（默认取 config/pilot2.yaml 的 experiment_id）")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("prepare", "plan", "aggregate", "report"):
        sub.add_parser(name)
    rp = sub.add_parser("run")
    rp.add_argument("--execute", action="store_true", help="真实调用 judge（花钱）")
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    cfg, facts, exp_dir = _ctx(args)
    try:
        if args.cmd == "prepare":
            m = prepare(exp_dir, cfg, facts)
            print(f"已准备：{m['n_units']} 个待审单元，{m['n_groups']} 个组；rubric {m['rubric_version']}")
            for n in m["not_reviewed"]:
                print("  未送审：", n["candidate_id"], "—", n["reason"])
        elif args.cmd == "plan":
            p = call_plan(exp_dir, cfg)
            print(json.dumps(p, ensure_ascii=False, indent=2))
            for j in cfg.review.enabled_judges():
                print(f"  judge {j.judge_id}: {j.provider}/{j.model_id}；密钥 {j.api_key_env} {'已设置' if os.environ.get(j.api_key_env) else '未在当前环境变量中（运行时会从 .env 读取）'}"
                      + ("；与 generator 同一模型" if j.model_id == cfg.generator.model_id else ""))
            if not cfg.review.enabled_judges():
                print("  还没有启用的 judge：请在 config/pilot2.yaml 的 review.judges 里配置（优先不同模型家族）。")
        elif args.cmd == "run":
            if not args.execute:
                print("未加 --execute：只做 plan，不调用 API。")
                print(json.dumps(call_plan(exp_dir, cfg), ensure_ascii=False, indent=2))
                return 0
            print(json.dumps(Runner(exp_dir, cfg).run(), ensure_ascii=False))
        elif args.cmd == "aggregate":
            print(json.dumps(aggregate(exp_dir, cfg), ensure_ascii=False, indent=2))
            print("已写出：", write_blind_review_queue(exp_dir))
        elif args.cmd == "report":
            demo_dir = cfg.paths.resolve("demos")
            pool = DemoPool.load(demo_dir) if (demo_dir / "fewshot_generate_family_v1.jsonl").exists() else None
            print("已写出：", build_report(exp_dir, cfg, pool))
            print("已写出：", build_story_sheet(exp_dir, cfg))
    except FileNotFoundError as e:
        print("失败：找不到文件（", e, "）。请确认实验目录存在，并且已先运行 `python src/run_review.py prepare`。")
        return 1
    except (ReviewMismatch, RuntimeError) as e:
        print("失败：", e)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
