"""把研究者核查过的 canonical 示范池导出为真正发给模型的 few-shot 文件（不调用 API、不花钱）。

    python src/build_fewshot_demos.py            # 校验 + 导出三个文件 + 报告到 datasets/demonstrations/
    python src/build_fewshot_demos.py --check    # 只校验，不写文件

输入（只读，不修改）：datasets/demonstrations/new_generation_demos_v1.jsonl
输出：
    fewshot_propose_bundles_v1.jsonl     每个示范知识组一行：{demo_id, mode, target_levels, input, output}
    fewshot_generate_family_v1.jsonl     每个（示范, approved 等级）一行：{demo_id, mode, level, input, output}
    fewshot_manifest_v1.json             来源与输出的哈希、各示范的 approved / excluded 等级
    fewshot_conversion_report_v1.md      给研究者核对的可读报告（不发给模型）
"""
from __future__ import annotations

import argparse
import json
import sys

from core.common import (
    DEMO_CANONICAL_PATH, DEMO_FAMILY_PATH, DEMO_MANIFEST_PATH, DEMO_PROPOSE_PATH, DEMO_REPORT_PATH, write_jsonl,
)
from fewshot.demos import (
    DemoError, build_projections, check_canonical, load_canonical, make_manifest, render_review_sheet,
)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="只校验，不写文件")
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        records = load_canonical(DEMO_CANONICAL_PATH)
    except (DemoError, OSError) as e:
        print("读取 canonical 示范池失败：", e)
        return 1
    items = [i for r in records for i in check_canonical(r)]
    n_err = sum(i["severity"] == "error" for i in items)
    n_warn = sum(i["severity"] == "warning" for i in items)
    print(f"canonical：{len(records)} 组示范；校验 error {n_err} 条，warning {n_warn} 条。")
    for i in items:
        if i["severity"] == "error":
            print(f"  [error] {i['demo_id']}{('-' + i['level']) if i['level'] else ''} {i['code']}: {i['message']}")
    if n_err:
        print("存在 error，未导出。请先修正 canonical 池（本脚本不会改动它）。")
        return 1
    propose, family = build_projections(records)
    print(f"projection：propose_bundles {len(propose)} 条；generate_family {len(family)} 条。")
    if args.check:
        return 0
    write_jsonl(DEMO_PROPOSE_PATH, propose)
    write_jsonl(DEMO_FAMILY_PATH, family)
    manifest = make_manifest(DEMO_CANONICAL_PATH, DEMO_PROPOSE_PATH, DEMO_FAMILY_PATH, records, len(propose), len(family))
    DEMO_MANIFEST_PATH.write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    DEMO_REPORT_PATH.write_text(render_review_sheet(records, items, manifest), encoding="utf-8")
    for p in (DEMO_PROPOSE_PATH, DEMO_FAMILY_PATH, DEMO_MANIFEST_PATH, DEMO_REPORT_PATH):
        print("已写出：", p)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
