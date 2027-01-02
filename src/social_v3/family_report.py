"""把题族整理成批次报告里的 Markdown（离线）。版本信息只取生成记录里实际保存的字段。"""
from __future__ import annotations

import re

from social_v3 import render, stages
from social_v3.settings import Run, StageError, rows


def prompt_label(record: dict) -> str:
    """按记录的 prompt 字段；绝不从 revision 推断。"""
    name = record.get("prompt")
    if not name:
        return "prompt 版本未记录"
    m = re.search(r"v(\d+)_(\d+)", name)
    return f"prompt v{m.group(1)}.{m.group(2)}" if m else f"prompt {name}"


def version_label(record: dict) -> str:
    revision = record.get("revision", 0)
    return f"{prompt_label(record)}，{f'第 {revision} 次修订' if revision else '首次生成'}"


def family_markdown(fact: dict, record: dict) -> str:
    inp, out, fid = fact["inputs"], record["output"], fact["fact_id"]
    if out["status"] != "candidate":
        return f"### {fid}\n\n{version_label(record)}：{out['status']}，{out['affected_module']}：{out['reason']}\n"
    table = render.render_family(inp, out)
    key = lambda e, q, a: next(r["gold"] for r in table
                               if r["ending"] == e and r["question_id"] == q and r["alignment"] == a)
    both = lambda e, q: f"{key(e, q, 'aligned')} / {key(e, q, 'conflicting')}" if q in ("q1", "q2") \
        else key(e, q, "conflicting")
    name = f"{fid}_rev{record['revision']}" if record["revision"] else fid
    lines = [
        f"### {fid}", "",
        f"{version_label(record)}　｜　真实值 **{inp['world_value']}**，错误值 **{inp['alternative_value']}**　｜　"
        f"{inp['template_id']}　｜　A = {inp['agent_name']}，B = {inp['knower_name']}　｜　[全部版本](readable/{name}.md)", "",
        f"**Q0**　{inp['q0']} → {inp['world_value']}", "",
        "**共享开头**", "", f"> {out['shared_prefix']}", "",
        f"`{{{{CLAIM_SPAN}}}}`：一致版 *{inp['claim_aligned']}*；冲突版 *{inp['claim_conflicting']}*。", "",
        f"**线索**　experience：*{out['knower_cue_experience']}*　｜　source：*{out['knower_cue_source']}*", "",
        "**S0**", "", f"> {out['s0']['action']}", "",
        f"- Q1　{out['q1']} → {both('S0', 'q1')}",
        f"- Q2　{out['s0']['q2']} → {both('S0', 'q2')}",
        f"- Q3　{out['q3']} → {inp['world_value']}", "",
        "**S1**", "", f"> {out['s1']['ending']}", "",
        f"- Q2　{out['s1']['q2']} → {both('S1', 'q2')}",
        f"- Q2-K　{out['s1']['q2k']} → {inp['world_value']}", "",
    ]
    s2 = out["s2"]
    body = " ".join(x for x in (
        s2["setup"], f"{inp['knower_name']}, {{{{KNOWER_CUE}}}}, {s2['knower_access']}.",
        s2["lead"].replace("{{B_SUBJ}}", inp["b_subject"]).replace("{{A_OBJ}}", inp["a_object"]) + ":",
        s2["message"], s2["reply"]) if x)
    lines += ["**S2**", "", f"> {body}", "",
              f"- Q2　{s2['q2']} → {both('S2', 'q2')}", f"- Q2-K　{s2['q2k']} → {inp['world_value']}",
              f"- 探索题（无标准答案）　{s2['probe']}", ""]
    return "\n".join(lines)


def families_markdown(run: Run, fact_ids: list[str]) -> str:
    facts = {f["fact_id"]: f for f in rows(run.locked)}
    records = stages.latest(run)
    missing = [f for f in fact_ids if f not in records]
    if not fact_ids or missing:
        raise StageError(f"没有生成结果：{missing or '请给出 --facts'}")
    return "\n".join(family_markdown(facts[f], records[f]) for f in fact_ids)
