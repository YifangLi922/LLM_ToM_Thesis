"""judge 调用层：OpenAI（Responses API，strict Structured Outputs）与 OpenRouter（chat/completions）两种 provider。

要点：
  * 输出一律由本地 pydantic schema 校验；校验失败时把具体问题作为 `previous_output_problem` 反馈后最多重试 `max_parse_retries` 次
    （重试与首次使用同一指令，所有 judge 一视同仁）；
  * 纯 API 层错误（连接/超时/限流/鉴权）**不是**“judge 的判断”：返回 ok=False 且 error_type=api_error，由调用方决定不保存、续跑时重试；
  * 不打印、不保存 API key；可注入 post / openai_client 以便离线测试。
"""
from __future__ import annotations

import json
import os
import re
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from typing import Any, Callable, Type

from openai.lib._pydantic import to_strict_json_schema
from pydantic import BaseModel, ValidationError

from generation.config_v2 import JudgeCfg
from core.llm_client import ERR_API, ERR_INCOMPLETE, call_structured, make_client

ERR_PARSE = "output_unparseable"
RETRYABLE_HTTP = {0, 408, 429, 500, 502, 503, 504}


@dataclass
class JudgeCall:
    ok: bool
    parsed: BaseModel | None = None
    error_type: str | None = None
    error_detail: str | None = None
    output_text: str | None = None
    usage: dict[str, Any] | None = None
    elapsed_s: float = 0.0
    attempts: list[dict[str, Any]] = field(default_factory=list)
    served_by: dict[str, Any] | None = None

    def log_dict(self) -> dict[str, Any]:
        return {"ok": self.ok, "error_type": self.error_type, "error_detail": self.error_detail, "output_text": self.output_text,
                "usage": self.usage, "elapsed_s": round(self.elapsed_s, 2), "attempts": self.attempts, "served_by": self.served_by}


def _extract_json(text: str) -> Any:
    t = text.strip()
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", t, flags=re.IGNORECASE)
    try:
        return json.loads(t)
    except json.JSONDecodeError:
        i, j = t.find("{"), t.rfind("}")
        if i >= 0 and j > i:
            return json.loads(t[i:j + 1])
        raise


def _validate(text: str, model: Type[BaseModel]) -> tuple[BaseModel | None, str | None]:
    try:
        obj = _extract_json(text)
    except json.JSONDecodeError as e:
        return None, f"not valid JSON: {e}"
    try:
        return model.model_validate(obj), None
    except ValidationError as e:
        return None, "; ".join(f"{'.'.join(map(str, d['loc'])) or '(root)'}: {d['msg']}" for d in e.errors())[:800]


def default_post(url: str, key: str, body: dict[str, Any], timeout: int = 300) -> tuple[int, dict[str, Any]]:
    req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), method="POST",
                                 headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode("utf-8"))
        except Exception:       # noqa: BLE001
            return e.code, {"error": "unparseable error body"}
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        return 0, {"error": f"{type(e).__name__}: {e}"}
    except json.JSONDecodeError:
        return 0, {"error": "invalid json in response"}


def build_openrouter_body(j: JudgeCfg, instructions: str, user_text: str, schema_model: Type[BaseModel], schema_name: str) -> dict[str, Any]:
    body: dict[str, Any] = {"model": j.model_id, "max_tokens": j.max_tokens,
                            "messages": [{"role": "system", "content": instructions}, {"role": "user", "content": user_text}]}
    if j.reasoning_effort:
        body["reasoning"] = {"effort": j.reasoning_effort}
    elif j.thinking is not None:
        body["reasoning"] = {"enabled": bool(j.thinking)}
    if j.pinned_provider:
        body["provider"] = {"order": [j.pinned_provider], "allow_fallbacks": False}
    if j.temperature is not None:
        body["temperature"] = j.temperature
    body["response_format"] = ({"type": "json_schema", "json_schema": {"name": schema_name, "strict": True, "schema": to_strict_json_schema(schema_model)}}
                               if j.structured_outputs else {"type": "json_object"})
    return body


def _api_key(env: str) -> str:
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass
    key = os.environ.get(env)
    if not key:
        raise RuntimeError(f"环境变量 {env} 未设置（密钥放在 .env 里，不要写进配置或提交）")
    return key


def call_judge(
    j: JudgeCfg, *, instructions: str, payload: dict[str, Any], schema_model: Type[BaseModel], schema_name: str,
    base_url: str = "https://openrouter.ai/api/v1", max_api_retries: int = 2, max_parse_retries: int = 1,
    openai_client: Any = None, post: Callable[..., tuple[int, dict[str, Any]]] = default_post, sleep: Callable[[float], None] = time.sleep,
) -> JudgeCall:
    t0 = time.time()
    result = JudgeCall(ok=False)
    feedback: str | None = None
    for parse_try in range(1 + max_parse_retries):
        body_payload = dict(payload) if feedback is None else {**payload, "previous_output_problem": feedback}
        user_text = json.dumps(body_payload, ensure_ascii=False, indent=2)
        if j.provider == "openai":
            client = openai_client or make_client()
            r = call_structured(client, model=j.model_id, instructions=instructions, user_payload=body_payload, schema_model=schema_model,
                                schema_name=schema_name, max_output_tokens=j.max_tokens, max_retries=max_api_retries)
            result.usage, result.output_text, result.served_by = r.usage, r.output_text, {"model": j.model_id}
            result.attempts.append({"try": parse_try + 1, "ok": r.ok, "error_type": r.error_type, "error_detail": r.error_detail})
            if r.ok:
                result.ok, result.parsed, result.error_type, result.error_detail = True, r.parsed, None, None
                break
            result.error_type, result.error_detail = r.error_type, r.error_detail
            if r.error_type in (ERR_API, ERR_INCOMPLETE):
                break
            feedback = f"{r.error_type}: {r.error_detail}"
            continue
        # ---- openrouter
        key = _api_key(j.api_key_env)
        body = build_openrouter_body(j, instructions, user_text, schema_model, schema_name)
        status, resp = 0, {}
        for k in range(1, max_api_retries + 2):
            status, resp = post(base_url.rstrip("/") + "/chat/completions", key, body)
            has_choice = status == 200 and isinstance(resp, dict) and resp.get("choices")
            if has_choice or status not in RETRYABLE_HTTP and not (status == 200):
                break
            if k <= max_api_retries:
                sleep(3 * k)
        ch = (resp.get("choices") or [{}])[0] if isinstance(resp, dict) else {}
        content = (ch.get("message") or {}).get("content")
        result.usage = (resp.get("usage") if isinstance(resp, dict) else None) or None
        result.served_by = {"model": resp.get("model") if isinstance(resp, dict) else None,
                            "provider": resp.get("provider") if isinstance(resp, dict) else None}
        if status != 200 or not ch:
            detail = json.dumps(resp.get("error", resp) if isinstance(resp, dict) else resp, ensure_ascii=False)[:400]
            result.attempts.append({"try": parse_try + 1, "ok": False, "error_type": ERR_API, "error_detail": f"HTTP {status}: {detail}"})
            result.error_type, result.error_detail = ERR_API, f"HTTP {status}: {detail}"
            break
        if ch.get("finish_reason") == "length" or not (content or "").strip():
            why = "truncated (finish_reason=length; raise max_tokens)" if ch.get("finish_reason") == "length" else "empty content"
            result.attempts.append({"try": parse_try + 1, "ok": False, "error_type": ERR_INCOMPLETE, "error_detail": why})
            result.error_type, result.error_detail = ERR_INCOMPLETE, why
            break
        result.output_text = content
        parsed, problem = _validate(content, schema_model)
        result.attempts.append({"try": parse_try + 1, "ok": parsed is not None, "error_type": None if parsed else ERR_PARSE, "error_detail": problem})
        if parsed is not None:
            result.ok, result.parsed, result.error_type, result.error_detail = True, parsed, None, None
            break
        result.error_type, result.error_detail = ERR_PARSE, problem
        feedback = problem
    result.elapsed_s = time.time() - t0
    return result
