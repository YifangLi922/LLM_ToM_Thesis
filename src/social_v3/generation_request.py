"""造题请求的唯一组装入口（不调用任何 API）。

初次生成、重试（原样重发）和修订请求都必须由这里组装，保证：
- 知识记录只按白名单字段进入请求，绝不整条发送；
- 不读取 Knowledge_Candidates_50_ZH.md（研究者构思只在那里）；
- 请求里出现中文即拒绝发送（研究者的构思和筛选建议都是中文）。
"""
from __future__ import annotations

import csv
import json
import random
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal, Union

import yaml
from openai.lib._pydantic import to_strict_json_schema
from pydantic import BaseModel, ConfigDict

from core.common import REPO_ROOT, read_jsonl

CONFIG_PATH = REPO_ROOT / "config" / "v3.yaml"

# 发给造题模型的字段白名单（与样例 inputs 一致）。增删字段须同步 guideline 第 5 节。
INPUT_FIELDS: tuple[str, ...] = (
    "fact_id", "category", "scope", "q0", "world_value", "alternative_value",
    "claim_aligned", "claim_conflicting", "source_urls", "agent_name", "knower_name",
    "template_id", "answer_type", "referent", "b_subject", "a_object",
)

# 生成控制字段：只给宽泛方向，来自独立的场景分配表，不属于锁定的事实。表里的中文列从不读入请求。
CONTROL_FIELDS = ("preferred_setting_category", "avoid_settings")
SETTING_CATEGORIES = (
    "home and family life", "celebrations and gifts", "children's crafts and play", "school or adult classes",
    "hobby clubs and games", "food and cooking", "travel and trip planning", "outdoor activities and nature",
    "arts and performance", "shopping and custom orders", "workplace projects", "community events and volunteering",
)

_CJK = re.compile("[\u3000-\u30ff\u3400-\u9fff\uff00-\uffef]")


class RequestError(ValueError):
    pass


# ------------------------------------------------------------------ 输出结构
class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class S0(_Strict):
    action: str
    q2: str


class S1(_Strict):
    ending: str
    q2: str
    q2k: str


class S2(_Strict):
    setup: str
    knower_access: str
    lead: str
    message: str
    reply: str
    q2: str
    q2k: str
    probe: str


class CandidateFamily(_Strict):
    status: Literal["candidate"]
    setting: str
    shared_prefix: str
    knower_cue_experience: str
    knower_cue_source: str
    q1: str
    q3: str
    s0: S0
    s1: S1
    s2: S2
    risk_notes: list[str]


class NeedsRevision(_Strict):
    status: Literal["needs_revision"]
    affected_module: Literal["inputs", "setting", "shared_prefix", "cues", "s0", "s1", "s2", "probe"]
    reason: str


# 接口要求根节点是对象，所以两种返回封装在 result 里；适配器读取时拆出。
# 不要给这些类写 docstring：它会进入发给模型的 JSON Schema。
class GeneratorEnvelope(_Strict):
    result: Union[CandidateFamily, NeedsRevision]


# ------------------------------------------------------------------ 配置与输入
@dataclass(frozen=True)
class V3Config:
    candidates: Path
    samples: Path
    prompt: Path
    allocation: Path
    model_id: str
    max_output_tokens: int
    reasoning_effort: str
    demos: tuple[str, ...]
    seed: int
    masculine: tuple[str, ...]
    feminine: tuple[str, ...]


def load_config(path: Path = CONFIG_PATH) -> V3Config:
    c = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    return V3Config(
        **{k: REPO_ROOT / v for k, v in c["paths"].items()},
        model_id=c["generator"]["model_id"], max_output_tokens=c["generator"]["max_output_tokens"],
        reasoning_effort=c["generator"]["reasoning_effort"],
        demos=tuple(c["demos"]), seed=c["names"]["seed"],
        masculine=tuple(c["names"]["masculine"]), feminine=tuple(c["names"]["feminine"]),
    )


def assign_names(cfg: V3Config, priority: int) -> dict[str, str]:
    """按 priority 确定性分配两个不同的名字：20 个名字每 10 条知识轮一遍。"""
    block, pos = divmod(priority - 1, (len(cfg.masculine) + len(cfg.feminine)) // 2)
    pool = [*cfg.masculine, *cfg.feminine]
    random.Random(f"{cfg.seed}|names|{block}").shuffle(pool)
    a, b = pool[2 * pos], pool[2 * pos + 1]
    return {
        "agent_name": a, "knower_name": b,
        "b_subject": "He" if b in cfg.masculine else "She",
        "a_object": "him" if a in cfg.masculine else "her",
    }


def target_inputs(cfg: V3Config, fact_id: str) -> dict[str, Any]:
    rows = {r["fact_id"]: r for r in read_jsonl(cfg.candidates)}
    if fact_id not in rows:
        raise RequestError(f"知识库里没有 {fact_id}")
    record = rows[fact_id]
    return whitelist({**record, **assign_names(cfg, record["priority"])})


def whitelist(record: dict[str, Any]) -> dict[str, Any]:
    missing = [k for k in INPUT_FIELDS if record.get(k) in (None, "", [])]
    if missing:
        raise RequestError(f"{record.get('fact_id')}: 缺少字段 {missing}")
    return {k: record[k] for k in INPUT_FIELDS}


def load_demos(cfg: V3Config) -> list[tuple[dict[str, Any], dict[str, Any]]]:
    rows = {r["inputs"]["fact_id"]: r for r in read_jsonl(cfg.samples)}
    out = []
    for fid in cfg.demos:
        output = CandidateFamily.model_validate(rows[fid]["output"]).model_dump()
        out.append((whitelist(rows[fid]["inputs"]), output))
    return out


def generation_controls(cfg: V3Config, fact_id: str) -> dict[str, Any]:
    """场景分配表里这条知识的控制字段；没有填就不发。"""
    with open(cfg.allocation, encoding="utf-8-sig", newline="") as f:
        row = next((r for r in csv.DictReader(f) if r["fact_id"] == fact_id), None)
    if row is None:
        return {}
    out: dict[str, Any] = {}
    category = row["preferred_setting_category"].strip()
    if category:
        if category not in SETTING_CATEGORIES:
            raise RequestError(f"{fact_id}: 未知场景类别 {category!r}")
        out["preferred_setting_category"] = category
    avoid = [x.strip() for x in row["avoid_settings"].split(";") if x.strip()]
    if avoid:
        out["avoid_settings"] = avoid
    return out


# ------------------------------------------------------------------ 组装
def _dump(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=2)


def _check_language(body: dict[str, Any]) -> None:
    hit = _CJK.search(json.dumps(body, ensure_ascii=False))
    if hit:
        text = json.dumps(body, ensure_ascii=False)
        raise RequestError(f"请求中出现中文或全角字符，拒绝发送：…{text[max(0, hit.start() - 40):hit.start() + 40]}…")


def build_request(cfg: V3Config, fact_id: str) -> dict[str, Any]:
    """返回 OpenAI Responses API 的完整请求体。"""
    messages: list[dict[str, str]] = []
    for inputs, output in load_demos(cfg):
        messages.append({"role": "user", "content": _dump(inputs)})
        messages.append({"role": "assistant", "content": _dump({"result": output})})
    target = target_inputs(cfg, fact_id)
    if target["fact_id"] in cfg.demos:
        raise RequestError("示范知识不能作为造题目标")
    controls = generation_controls(cfg, fact_id)
    messages.append({"role": "user", "content": _dump({**target, "generation_controls": controls} if controls else target)})
    body = {
        "model": cfg.model_id,
        "instructions": cfg.prompt.read_text(encoding="utf-8"),
        "input": messages,
        "text": {"format": {"type": "json_schema", "name": "item_family", "strict": True,
                            "schema": to_strict_json_schema(GeneratorEnvelope)}},
        "reasoning": {"effort": cfg.reasoning_effort},
        "max_output_tokens": cfg.max_output_tokens,
        "store": False,
    }
    _check_language(body)
    return body


def build_revision_request(cfg: V3Config, fact_id: str, previous_output: dict[str, Any],
                           issues: list[str]) -> dict[str, Any]:
    """在原请求后追加上一版输出和问题描述。issues 只应描述哪里不合格，不得给出情节建议。"""
    body = build_request(cfg, fact_id)
    previous = GeneratorEnvelope.model_validate({"result": previous_output}).model_dump()
    body["input"] = [*body["input"],
                     {"role": "assistant", "content": _dump(previous)},
                     {"role": "user", "content": _dump({"revision_feedback": list(issues)})}]
    _check_language(body)
    return body
