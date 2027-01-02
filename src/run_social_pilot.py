"""Pilot v3 唯一入口。不带 --execute 的命令都不调用 API。

用法（仓库根目录；--run 默认 pilot1）：
  离线：
    python src/run_social_pilot.py inspect
    python src/run_social_pilot.py screen                 # 生成初筛表 screening.csv
    python src/run_social_pilot.py selftest --offline     # 模拟全流程
    python src/run_social_pilot.py dev-sheet              # 5 个样例的可读材料
    python src/run_social_pilot.py preview --fact V3_A5_1
    python src/run_social_pilot.py plan --facts 20 --samples 1
  收费（须同时给 --execute 和 --budget-usd，预算按整个 run 累计）：
    preflight / calibrate --confirmed-positives ... / generate --facts ID... / revise --fact X (--issue "..." | --issues-file F) / review [--facts ID...] / evaluate
  其余：
    hold|release --fact X --reason "..." / family-text --facts ID... / seal-rubric / lock / render / export-review / freeze --all-qualified / score / report / diversity
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from core.common import REPO_ROOT, read_jsonl
from social_v3 import calibrate, evaluate, family_report, mock, pool, scoring, stages
from social_v3.api import Gateway
from social_v3.diversity import write_report
from social_v3.generation_request import RequestError, build_request, build_revision_request, load_config
from social_v3.settings import Run, StageError, load_settings

PAID = ("preflight", "calibrate", "generate", "revise", "review", "evaluate")
OFFLINE = ("inspect", "screen", "selftest", "dev-sheet", "preview", "plan", "lock", "seal-rubric", "render",
           "export-review", "freeze", "score", "report", "diversity",
           "hold", "release", "family-text")


def render_preview(body: dict) -> str:
    n = len(body["input"])
    parts = [f"model: {body['model']}\nreasoning: {body['reasoning']}\nmax_output_tokens: {body['max_output_tokens']}\nstore: {body['store']}",
             "=" * 30 + " instructions " + "=" * 30, body["instructions"]]
    for i, m in enumerate(body["input"]):
        label = ("示范 %d" % (i // 2 + 1) if i < 4 else ("目标知识输入", "上一版输出", "修订意见")[i - 4])
        parts += ["=" * 30 + f" 消息 {i + 1}/{n} · {m['role']}（{label}） " + "=" * 30, m["content"]]
    parts += ["=" * 30 + " 输出结构 (text.format) " + "=" * 30,
              json.dumps(body["text"]["format"], ensure_ascii=False, indent=2)]
    return "\n\n".join(parts) + "\n"


def parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in (*OFFLINE, *PAID):
        p = sub.add_parser(name)
        p.add_argument("--run", default="pilot1")
        if name in PAID:
            p.add_argument("--execute", action="store_true", help="真正发送请求；否则只预览")
            p.add_argument("--budget-usd", type=float)
        if name in ("preview", "revise"):
            p.add_argument("--fact", required=True)
            p.add_argument("--issue", action="append", help="修订意见（英文）：只说哪里不合格")
            p.add_argument("--issues-file", type=Path, help="JSON：{fact_id: [修订意见, ...]}")
        if name in ("hold", "release"):
            p.add_argument("--fact", required=True)
            p.add_argument("--reason", required=True)
        if name in ("review", "family-text"):
            p.add_argument("--facts", nargs="+", default=[], help="只处理这些 fact_id")
        if name == "review":
            p.add_argument("--hold", nargs="*", default=[], help="暂不评审的 fact_id")
        if name == "generate":
            p.add_argument("--facts", nargs="+", required=True, help="要生成的 fact_id，只发送这些")
        if name == "calibrate":
            p.add_argument("--confirmed-positives", nargs="+", required=True)
        if name in ("plan", "evaluate"):
            p.add_argument("--samples", type=int, default=1)
        if name == "plan":
            p.add_argument("--facts", type=int, default=20)
            p.add_argument("--from-frozen", action="store_true")
        if name == "evaluate":
            p.add_argument("--resume", action="store_true", help="默认即续跑：已有有效结果的请求不重发")
        if name == "selftest":
            p.add_argument("--offline", action="store_true", required=True)
        if name == "freeze":
            p.add_argument("--all-qualified", action="store_true", required=True)
        if name == "diversity":
            p.add_argument("--input", type=Path, help="默认用本 run 的最新生成结果")
    return ap


def _issues(args: argparse.Namespace) -> list[str]:
    issues = list(args.issue or [])
    if args.issues_file:
        table = json.loads(args.issues_file.read_text(encoding="utf-8"))
        if args.fact not in table:
            raise StageError(f"{args.issues_file} 里没有 {args.fact} 的修订意见")
        issues += table[args.fact]
    return issues


def _show(obj) -> None:
    print(json.dumps(obj, ensure_ascii=False, indent=2))


def run_command(args: argparse.Namespace) -> str:
    cfg, settings = load_config(), load_settings()
    run = Run(settings, args.run)
    cmd = args.cmd
    if cmd == "generate" and not args.execute:
        queue = stages.generation_queue(cfg, run, args.facts)
        print(f"[预览] 将发送 {len(queue)} 条造题请求：{[f['fact_id'] for f, _ in queue]}")
        return "确认后加上 --execute --budget-usd <累计上限>"
    if cmd in PAID and not args.execute:
        print(f"[预览] {cmd} 会调用收费接口。加上 --execute --budget-usd <累计上限> 才会发送。")
        _show(evaluate.plan(run, 20, 1))
        return "确认费用后带 --execute 重跑"
    gateway = Gateway(run, args.budget_usd) if cmd in PAID else None

    if cmd == "inspect":
        print("\n".join(pool.inspect(cfg, run)))
        return "python src/run_social_pilot.py screen"
    if cmd == "screen":
        print(f"输入 {cfg.candidates}\n输出 {pool.screen(cfg, run)}")
        return "填写 screening_decision 后运行 lock"
    if cmd == "selftest":
        _show(mock.selftest(cfg, settings, REPO_ROOT / settings["runs_dir"]))
        return "python src/run_social_pilot.py dev-sheet"
    if cmd == "dev-sheet":
        print(f"输出 {mock.dev_review_sheet(cfg, Run(settings, 'dev_samples'))}（readable/ 与 review_queue.csv）")
        return "人工确认哪些样例可作正例，再运行 calibrate --confirmed-positives ..."
    if cmd == "preview":
        issues, suffix = _issues(args), ""
        if issues:       # 修订请求预览：基于本 run 里这条知识的最新输出
            current = stages.latest(run).get(args.fact)
            if not current:
                raise StageError(f"{args.fact} 还没有可修订的生成结果")
            body, suffix = build_revision_request(cfg, args.fact, current["output"], issues), "_revision"
        else:
            body = build_request(cfg, args.fact)
        text = render_preview(body)
        out = REPO_ROOT / settings["runs_dir"] / "preview" / f"{args.fact}{suffix}.txt"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
        print(text)
        return f"预览未调用 API，已保存到 {out}"
    if cmd == "plan":
        _show(evaluate.plan(run, args.facts, args.samples, args.from_frozen))
        return "费用为粗略估算，不含造题、评审和重试"
    if cmd == "lock":
        added, total = pool.lock(cfg, run)
        print(f"新锁定 {added}，累计 {total} → {run.locked}")
        return "python src/run_social_pilot.py generate --facts <ID...> --execute --budget-usd <上限>"
    if cmd == "preflight":
        _show(evaluate.preflight(run, gateway, cfg))
        return f"检查 {run.preflight}：模型、服务商、推理模式是否符合预期"
    if cmd == "calibrate":
        print(f"输出 {calibrate.calibrate(cfg, run, gateway, args.confirmed_positives)}")
        return "查看误放/误拒，需要时修改 rubric 重跑；满意后运行 seal-rubric"
    if cmd == "seal-rubric":
        print(f"已封存 {calibrate.seal(run)}")
        return "screen → lock → generate"
    if cmd == "generate":
        _show(stages.generate(cfg, run, gateway, args.facts))
        return "python src/run_social_pilot.py render"
    if cmd == "revise":
        issues = _issues(args)
        if not issues:
            raise StageError("修订需要 --issue 或 --issues-file")
        print(stages.revise(cfg, run, gateway, args.fact, issues))
        return "render → review → export-review"
    if cmd in ("hold", "release"):
        stages.set_hold(run, args.fact, cmd, args.reason)
        return f"已记录到 {run.holds}"
    if cmd == "family-text":
        print(family_report.families_markdown(run, args.facts))
        return "以上为离线整理，未调用 API"
    if cmd == "render":
        _show(stages.render_all(run))
        print(f"可读材料 {run.readable}")
        return "python src/run_social_pilot.py review --execute --budget-usd <上限>"
    if cmd == "review":
        print("\n".join(stages.review_all(run, gateway, calibrate.sealed_rubric(run), tuple(args.hold), tuple(args.facts))))
        return "python src/run_social_pilot.py export-review"
    if cmd == "export-review":
        print(f"{stages.export_review(run)} 行 → {run.queue}")
        return "填写 decision/reviewer 等列，再 freeze --all-qualified"
    if cmd == "freeze":
        _show(stages.freeze(cfg, run))
        return "python src/run_social_pilot.py plan --from-frozen --samples 1"
    if cmd == "evaluate":
        _show(evaluate.evaluate(run, gateway, args.samples))
        return "python src/run_social_pilot.py score"
    if cmd == "score":
        scoring.score(run)
        print(f"输出 {run.scores}；需盲核的回答见 {run.manual}")
        return "python src/run_social_pilot.py report"
    if cmd == "report":
        print(scoring.report(run))
        return f"报告 {run.dir / 'report.md'}"
    source = read_jsonl(args.input) if args.input else list(stages.latest(run).values())
    table, summary = write_report(source, cfg, run.dir / "diversity")
    print(summary.read_text(encoding="utf-8"))
    return f"逐条记录（可填 setting_category / main_action_type）：{table}"


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        print(f"下一步：{run_command(args)}")
    except (StageError, RequestError) as e:
        print(f"停止：{e}")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
