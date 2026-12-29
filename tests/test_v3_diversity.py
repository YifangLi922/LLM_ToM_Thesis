import csv

from core.common import read_jsonl
from social_v3 import diversity
from social_v3.generation_request import load_config

CFG = load_config()


def test_report_records_settings_counts_repeats_and_keeps_annotations(tmp_path):
    samples = read_jsonl(CFG.samples)
    twin = {"fact_id": "X1", "output": samples[0]["output"]}
    failed = {"fact_id": "X2", "output": {"status": "needs_revision", "affected_module": "setting", "reason": "no natural scene"}}
    table_path, summary_path = diversity.write_report([*samples, twin, failed], CFG, tmp_path)

    with open(table_path, encoding="utf-8-sig", newline="") as f:
        rows = {r["fact_id"]: r for r in csv.DictReader(f)}
    assert len(rows) == 6
    assert rows["K28"]["s0_verb"] == "book"
    assert rows["K28"]["same_setting_as"] == "X1" and rows["X1"]["same_action_pattern_as"] == "K28"
    assert rows["K28"]["matches_demo"] == "setting actions"
    assert "no natural scene" in summary_path.read_text(encoding="utf-8")

    rows["K28"]["setting_category"] = "Other"
    with open(table_path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=diversity.COLUMNS)
        w.writeheader()
        w.writerows(rows.values())
    diversity.write_report([*samples, twin], CFG, tmp_path)
    assert "- Other: 1" in summary_path.read_text(encoding="utf-8")
