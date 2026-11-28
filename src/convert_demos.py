"""把研究者修改后的示范 Markdown 转成 datasets/demonstrations/generation_demos_v1.jsonl，并写转换报告。

用法（不调用 API、不花钱）：
    python src/convert_demos.py                 # 转换并写出 JSONL + conversion_report_v1.md
    python src/convert_demos.py --check         # 只检查转换是否成功，不写文件

修改 demo_review_v1.json（逐级审核状态）或 demo_conversion_meta_v1.json 后重新运行本脚本即可。
"""
from __future__ import annotations

import argparse
import sys

from common import DEMO_JSONL_PATH, DEMO_MD_PATH, DEMO_META_PATH, DEMO_REPORT_PATH, DEMO_REVIEW_PATH, write_jsonl
from demos import DemoError, convert, render_report


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="只检查，不写文件")
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        records, items, prov = convert(DEMO_MD_PATH, DEMO_META_PATH, DEMO_REVIEW_PATH)
    except DemoError as e:
        print("转换失败：", e)
        return 1
    n_err = sum(1 for i in items if i["kind"] == "check_error")
    print(f"解析 {len(records)} 组示范；转换条目 {len(items)} 条（其中程序检查 error {n_err} 条）。")
    for r in records:
        print(f"  {r['demo_id']} {r['locked_fact']['fact_id']}: 状态 {r['review']['level_status']}")
    if args.check:
        return 1 if n_err else 0
    write_jsonl(DEMO_JSONL_PATH, records)
    DEMO_REPORT_PATH.write_text(render_report(records, items, prov), encoding="utf-8")
    print("已写出：", DEMO_JSONL_PATH)
    print("已写出：", DEMO_REPORT_PATH)
    return 1 if n_err else 0


if __name__ == "__main__":
    raise SystemExit(main())
