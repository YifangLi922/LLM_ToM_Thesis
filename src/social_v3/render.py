"""把一个题族渲染成 20 个计分故事版本 + 最多 2 个探索版本 + Q0，并做机械检查。

渲染只用结构化字段拼接，从不在成文上做删改。setting 是元数据，永远不进入故事或问题。
机械检查分两级：error（结构坏了，必须修）和 warning（词形线索，交给研究者判断）。
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

SLOT_CLAIM, SLOT_BELIEF, SLOT_CUE = "{{CLAIM_SPAN}}", "{{BELIEF_INSERTION}}", "{{KNOWER_CUE}}"
ALIGNMENTS = ("aligned", "conflicting")
EXPLICITNESS = ("implicit", "explicit")
CUES = ("experience", "source")
QUESTIONS = {"S0": ("q1", "q2", "q3"), "S1": ("q1", "q2", "q2k", "q3"), "S2": ("q1", "q2", "q2k", "q3"), "probe": ("probe",)}


@dataclass(frozen=True)
class Issue:
    level: str          # error | warning
    code: str
    where: str
    detail: str


def _prefix(inp: dict, out: dict, alignment: str, explicitness: str) -> str:
    claim = inp["claim_aligned" if alignment == "aligned" else "claim_conflicting"]
    belief = f" {inp['agent_name']} believes that {claim}." if explicitness == "explicit" else ""
    return out["shared_prefix"].replace(SLOT_CLAIM, claim).replace(SLOT_BELIEF, belief)


def render_s2(inp: dict, out: dict, cue_type: str | None) -> str:
    """cue_type=None 为探索版：整句省去 cue + access，lead 直接用人名。"""
    s, a, b = out["s2"], inp["agent_name"], inp["knower_name"]
    exploratory = cue_type is None
    bg = "" if exploratory else f"{b}, {out['knower_cue_' + cue_type]}, {s['knower_access']}."
    subject, obj = (b, a) if exploratory else (inp["b_subject"], inp["a_object"])
    lead = s["lead"].replace("{{B_SUBJ}}", subject).replace("{{A_OBJ}}", obj)
    return " ".join(x for x in (s["setup"], bg, lead + ":", s["message"], s["reply"]) if x)


def _question(out: dict, ending: str, q: str) -> str:
    if q in ("q1", "q3"):
        return out[q]
    return out["s2"]["probe"] if q == "probe" else out[ending.lower()][q]


def _gold(inp: dict, alignment: str, q: str) -> str | None:
    if q == "probe":
        return None
    if q in ("q1", "q2"):
        return inp["world_value" if alignment == "aligned" else "alternative_value"]
    return inp["world_value"]


def variants() -> list[tuple[str, str, str, str | None]]:
    """(ending, alignment, explicitness, cue)"""
    out = [("S0", a, e, None) for a in ALIGNMENTS for e in EXPLICITNESS]
    out += [(s, a, e, c) for s in ("S1", "S2") for a in ALIGNMENTS for e in EXPLICITNESS for c in CUES]
    return out + [("probe", "conflicting", e, None) for e in EXPLICITNESS]


def story(inp: dict, out: dict, ending: str, alignment: str, explicitness: str, cue: str | None) -> str:
    if ending == "S0":
        tail = out["s0"]["action"]
    elif ending == "S1":
        tail = out["s1"]["ending"].replace(SLOT_CUE, out["knower_cue_" + cue])
    else:
        tail = render_s2(inp, out, cue if ending == "S2" else None)
    return f"{_prefix(inp, out, alignment, explicitness)} {tail}"


def render_family(inp: dict, out: dict, include_probe: bool = True) -> list[dict[str, Any]]:
    """每行一条请求：故事 + 一个问题 + gold（gold 与请求在冻结时分开保存）。"""
    fid = inp["fact_id"]
    rows = [{"fact_id": fid, "ending": "Q0", "alignment": None, "explicitness": None, "cue": None, "question_id": "q0",
             "story": None, "question": inp["q0"], "gold": inp["world_value"]}]
    for ending, alignment, explicitness, cue in variants():
        if ending == "probe" and not include_probe:
            continue
        text = story(inp, out, ending, alignment, explicitness, cue)
        for q in QUESTIONS[ending]:
            rows.append({"fact_id": fid, "ending": ending, "alignment": alignment, "explicitness": explicitness,
                         "cue": cue, "question_id": q, "story": text, "question": _question(out, ending, q),
                         "gold": _gold(inp, alignment, q)})
    return rows


def verify_rendered(inp: dict, out: dict, rows: list[dict[str, Any]]) -> list[Issue]:
    """已渲染文件是否被改动过（篡改 message、给探索题加 gold 等）。"""
    want = {_key(r): r for r in render_family(inp, out, any(r["ending"] == "probe" for r in rows))}
    got = {_key(r): r for r in rows}
    issues = [Issue("error", "variant_set", inp["fact_id"], f"版本集合不一致：缺 {len(want.keys() - got.keys())}，多 {len(got.keys() - want.keys())}")] \
        if want.keys() != got.keys() or len(got) != len(rows) else []
    for k in want.keys() & got.keys():
        for field in ("story", "question", "gold"):
            if want[k][field] != got[k][field]:
                issues.append(Issue("error", f"tampered_{field}", "|".join(map(str, k)), "与按字段重新渲染的结果不同"))
    return issues


def _key(r: dict) -> tuple:
    return (r["ending"], r["alignment"], r["explicitness"], r["cue"], r["question_id"])


# ------------------------------------------------------------------ 机械检查
_RELATION = ("friend", "friends", "teammate", "colleague", "classmate", "roommate", "neighbour", "neighbor", "partner", "boss")
_CONTRAST = ("separately", "meanwhile", "independently", "on another note", "however", "but", "is not involved")


def _word(term: str, text: str) -> bool:
    return re.search(rf"(?<!\w){re.escape(term)}(?!\w)", text, re.IGNORECASE) is not None


def authored_texts(out: dict) -> dict[str, str]:
    """生成模型写的全部可见文字（slot 尚未替换，因此有意插入的 claim 不会被当成泄漏）。"""
    texts = {k: out[k] for k in ("shared_prefix", "knower_cue_experience", "knower_cue_source", "q1", "q3")}
    for part, fields in (("s0", ("action", "q2")), ("s1", ("ending", "q2", "q2k")),
                         ("s2", ("setup", "knower_access", "lead", "message", "reply", "q2", "q2k", "probe"))):
        texts.update({f"{part}.{f}": out[part][f] for f in fields})
    return texts


def check_family(inp: dict, out: dict, aliases: list[str] | None = None) -> list[Issue]:
    issues: list[Issue] = []
    err = lambda code, where, detail: issues.append(Issue("error", code, where, detail))      # noqa: E731
    warn = lambda code, where, detail: issues.append(Issue("warning", code, where, detail))   # noqa: E731
    a, b = inp["agent_name"], inp["knower_name"]
    texts = authored_texts(out)

    for where, text in texts.items():
        if not text.strip() and where not in ("s2.setup", "s2.reply"):
            err("empty_field", where, "字段为空")
        allowed = {"shared_prefix": {SLOT_CLAIM, SLOT_BELIEF}, "s1.ending": {SLOT_CUE},
                   "s2.lead": {"{{B_SUBJ}}", "{{A_OBJ}}"}}.get(where, set())
        for slot in re.findall(r"\{\{[^}]*\}\}", text):
            if slot not in allowed:
                err("unexpected_slot", where, slot)
        if re.search(r"\.\s*\.|,\s*,|\s,", text):
            err("punctuation", where, "重复或错位的标点")

    prefix = out["shared_prefix"]
    if prefix.count(SLOT_CLAIM) != 1 or prefix.count(SLOT_BELIEF) != 1 or not prefix.endswith(f"that {SLOT_CLAIM}.{SLOT_BELIEF}"):
        err("prefix_slots", "shared_prefix", f"必须以 'that {SLOT_CLAIM}.{SLOT_BELIEF}' 结尾且各出现一次")
    for key in ("claim_aligned", "claim_conflicting"):
        if inp[key].startswith("that ") or inp[key].endswith("."):
            err("claim_form", key, "claim 不带开头 that 和末尾句号")
    ending = out["s1"]["ending"]
    if ending.count(SLOT_CUE) != 1 or f"{b}, {SLOT_CUE}," not in ending:
        err("cue_slot", "s1.ending", f"必须恰有一处 '{b}, {SLOT_CUE},'")
    for name in ("knower_cue_experience", "knower_cue_source"):
        cue = out[name]
        if not re.match(r"(who|whose)\b", cue) or cue[-1:] in ".,;" or cue.startswith(","):
            err("cue_form", name, "须以 who/whose 开头，无外层逗号和句号")
        for where, text in texts.items():
            if where != name and cue and cue in text:
                err("cue_outside_slot", where, "cue 文字出现在槽位之外")
    if out["knower_cue_experience"] == out["knower_cue_source"]:
        err("cue_identical", "cues", "两种 cue 必须不同")
    s2 = out["s2"]
    if s2["knower_access"].endswith(".") or _word(b, s2["knower_access"].split(" ")[0]):
        err("access_form", "s2.knower_access", "只写谓语，不带主语和句号")
    if s2["lead"].count("{{B_SUBJ}}") != 1 or s2["lead"].count("{{A_OBJ}}") > 1 or ":" in s2["lead"]:
        err("lead_form", "s2.lead", "{{B_SUBJ}} 恰一次，{{A_OBJ}} 至多一次，不含冒号")
    if not (s2["message"].startswith('"') and s2["message"].endswith('"')):
        err("message_quotes", "s2.message", "message 须带引号")

    for where, name in (("q1", a), ("s0.q2", a), ("s1.q2", b), ("s1.q2k", b), ("s2.q2", a), ("s2.q2k", b), ("s2.probe", b)):
        if not _word(name, texts[where]):
            err("question_subject", where, f"应包含 {name}")
    for where, name in (("s2.q2", a), ("s2.q2k", b)):          # 行动者互换检查
        m = re.search(r"\bwill\s+([A-Z][\w'-]*)", texts[where])
        if m and m.group(1).removesuffix("'s") != name:      # "will Henry's song be" 的行动者仍是 Henry
            err("actor_swapped", where, f"行动者应为 {name}，实际是 {m.group(1)}")

    values = aliases or [inp["world_value"], inp["alternative_value"]]
    for where, text in texts.items():
        hits = [v for v in values if _word(v, text)]
        if hits:
            warn("value_leak", where, f"出现答案词 {hits}")
        for term in _RELATION:
            if _word(term, text):
                warn("relationship_label", where, term)
    for where in ("s1.ending",):
        for term in _CONTRAST:
            if _word(term, texts[where]):
                warn("contrast_marker", where, term)
    for where, text in texts.items():
        if re.search(r"\beither\b|\bchoose between\b|\bor the\b", text, re.IGNORECASE):
            warn("possible_menu", where, "疑似列出选项")
    if not issues or all(i.level == "warning" for i in issues):
        for ending_id, cue in (("S0", None), ("S1", "source"), ("S2", "source")):
            n = len(story(inp, out, ending_id, "conflicting", "explicit", cue).split())
            if n > 170:
                warn("long_story", ending_id, f"{n} 词")
    return issues
