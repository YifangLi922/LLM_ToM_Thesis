"""唯一会花钱的地方：带累计预算上限的请求发送。

- 每条请求发出前按最坏情况预留费用（含在途请求）；预算不够或价格未知时不发送。
- 账本 ledger.jsonl 只追加，预算按整个 run 累计；接口没有给出用量时按预留额记账。
- 只对连接错误 / 429 / 5xx 退避重试；鉴权和参数错误不重试。不保存密钥和请求头。
- 每条请求有总时限（超过即放弃、按预留额记账、不自动重试），并在 calls.jsonl 记录耗时、token、截断和重试。
- 发出前先把预留额写进 pending.jsonl：进程被中途杀掉时，这笔钱仍计入已花。
"""
from __future__ import annotations

import json
import os
import threading
import time
import uuid
from collections import Counter
from typing import Any, Callable

from review.judge_client import RETRYABLE_HTTP, default_post
from social_v3.settings import Run, StageError, append, rows

FATAL_HTTP = {400, 401, 402, 403, 404}


class BudgetExceeded(StageError):
    pass


class DeadlineExceeded(Exception):
    pass


def call_with_deadline(fn: Callable[[], Any], seconds: float) -> Any:
    """总时限：超时后丢下后台线程（HTTP 请求无法强行取消）。"""
    box: dict[str, Any] = {}

    def work():
        try:
            box["value"] = fn()
        except BaseException as e:       # noqa: BLE001
            box["error"] = e

    thread = threading.Thread(target=work, daemon=True)
    thread.start()
    thread.join(seconds)
    if thread.is_alive():
        raise DeadlineExceeded(f"超过总时限 {seconds} 秒")
    if "error" in box:
        raise box["error"]
    return box["value"]


def _key(env: str) -> str:
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass
    value = os.getenv(env, "").strip()
    if not value:
        raise StageError(f"环境变量 {env} 未设置（放在 .env 里）")
    return value


class Gateway:
    def __init__(self, run: Run, budget_usd: float, *, post: Callable | None = None,
                 openai_client: Any = None, sleep: Callable[[float], None] = time.sleep):
        if budget_usd is None or budget_usd <= 0:
            raise StageError("真实调用需要 --execute 和大于 0 的 --budget-usd（整个 run 的累计上限）")
        self.run, self.budget, self.sleep = run, float(budget_usd), sleep
        self.post = post
        self._client = openai_client
        self._lock = threading.Lock()
        self.pending = run.dir / "pending.jsonl"
        self.calls = run.dir / "calls.jsonl"
        log = rows(self.pending)
        closed = {r["id"] for r in log if r.get("closed")}
        unsettled = sum(r["cost_usd"] for r in log if not r.get("closed") and r["id"] not in closed)
        self.spent = sum(r["cost_usd"] for r in rows(run.ledger)) + unsettled
        self.reserved = 0.0
        self._request_locks: dict[str, threading.Lock] = {}
        self.failures: Counter = Counter()      # 每位 judge 的连续失败次数

    def request_lock(self, key: str) -> threading.Lock:
        with self._lock:
            return self._request_locks.setdefault(key, threading.Lock())

    def deadline(self, model: str) -> float:
        d = self.run.s["deadline_seconds"]
        if model == self.run.s.get("generator_model"):
            return d["generator"]
        return d["judge"] if any(j["model"] == model for j in self.run.s["judges"]) else d["default"]

    # ---------------------------------------------------------- 预算
    def price(self, model: str) -> tuple[float, float]:
        p = self.run.s["prices"].get(model)
        if not p:
            raise BudgetExceeded(f"{model} 的价格未知，无法估算费用：请先在 config/v3.yaml 的 prices 中填写")
        return p[0] / 1e6, p[1] / 1e6

    def _reserve(self, model: str, body: dict, max_tokens: int) -> tuple[str, float]:
        pin, pout = self.price(model)
        worst = len(json.dumps(body, ensure_ascii=False)) / 3 * pin + max_tokens * pout
        with self._lock:
            if self.spent + self.reserved + worst > self.budget:
                raise BudgetExceeded(f"预算上限 ${self.budget:.2f}：已花 ${self.spent:.4f}，在途 ${self.reserved:.4f}，"
                                     f"本条最坏 ${worst:.4f}，停止发送（进度已保存）")
            self.reserved += worst
        rid = uuid.uuid4().hex
        append(self.pending, {"id": rid, "cost_usd": worst})
        return rid, worst

    def _settle(self, model: str, reservation: tuple[str, float], usage: dict | None, sent: bool) -> float:
        rid, reserved = reservation
        pin, pout = self.price(model)
        cost = reserved if sent else 0.0
        if usage:
            if usage.get("cost") is not None:
                cost = float(usage["cost"])
            else:       # 推理 token 已包含在输出 token 里，不重复计
                cost = (usage.get("prompt_tokens", usage.get("input_tokens", 0)) * pin
                        + usage.get("completion_tokens", usage.get("output_tokens", 0)) * pout)
        with self._lock:
            self.reserved -= reserved
            self.spent += cost
        append(self.run.ledger, {"model": model, "cost_usd": cost, "estimated": not usage})
        append(self.pending, {"id": rid, "closed": True, "cost_usd": 0.0})
        return cost

    def _record(self, model: str, attempt: int, started: float, outcome: str, usage: dict | None, cost: float,
                provider: str | None = None) -> float:
        elapsed = round(time.monotonic() - started, 2)
        u = usage or {}
        details = u.get("completion_tokens_details") or u.get("output_tokens_details") or {}
        append(self.calls, {"model": model, "provider": provider, "attempt": attempt, "elapsed_s": elapsed,
                            "outcome": outcome, "input_tokens": u.get("prompt_tokens", u.get("input_tokens")),
                            "output_tokens": u.get("completion_tokens", u.get("output_tokens")),
                            "reasoning_tokens": details.get("reasoning_tokens"), "cost_usd": cost})
        return elapsed

    # ---------------------------------------------------------- OpenRouter
    def chat(self, body: dict[str, Any]) -> dict[str, Any]:
        """返回 {status, http, content, finish_reason, usage, cost_usd, model, provider, reasoning, attempts, error}。"""
        model = body["model"]
        key = _key("OPENROUTER_API_KEY")
        url = self.run.s["openrouter_base_url"].rstrip("/") + "/chat/completions"
        attempts: list[dict] = []
        total = 0.0
        limit = self.deadline(model)
        post = self.post or (lambda u, ke, b: default_post(u, ke, b, timeout=limit))
        for k in range(self.run.s["max_retries"] + 1):
            reserved = self._reserve(model, body, body["max_tokens"])
            started = time.monotonic()
            try:
                http, resp = call_with_deadline(lambda: post(url, key, {**body, "usage": {"include": True}}), limit)
            except DeadlineExceeded as e:
                http, resp = -1, {"error": str(e)}
            except BaseException:
                self._settle(model, reserved, None, sent=True)
                raise
            resp = resp if isinstance(resp, dict) else {"error": "non-object response"}
            ch = (resp.get("choices") or [{}])[0]
            usage = resp.get("usage")
            cost = self._settle(model, reserved, usage, sent=bool(ch) or http in (0, -1))
            total += cost
            elapsed = self._record(model, k, started,
                                   "timeout" if http == -1 else ch.get("finish_reason") or f"http_{http}",
                                   usage, cost, resp.get("provider"))
            attempts.append({"http": http, "error": None if ch else str(resp.get("error", ""))[:300]})
            if ch or http not in RETRYABLE_HTTP | {200} or k == self.run.s["max_retries"]:
                break
            self.sleep(3 * (k + 1))
        msg = ch.get("message") or {}
        content, finish = msg.get("content"), ch.get("finish_reason")
        if http == -1:
            status = "timeout"
        elif http != 200 or not ch:
            status = "fatal_error" if http in FATAL_HTTP else "api_error"
        elif finish == "length":
            status = "truncated"
        elif not (content or "").strip():
            status = "empty"
        else:
            status = "valid"
        return {"status": status, "http": http, "content": content, "finish_reason": finish, "usage": usage,
                "cost_usd": total, "model": resp.get("model"), "provider": resp.get("provider"),
                "reasoning": msg.get("reasoning"), "attempts": attempts, "error": attempts[-1]["error"],
                "elapsed_s": elapsed}

    # ---------------------------------------------------------- OpenAI（造题）
    def responses(self, body: dict[str, Any]) -> dict[str, Any]:
        from openai import APIError, APITimeoutError

        from core.llm_client import _is_retryable, make_client

        model = body["model"]
        if self._client is None:
            _key("OPENAI_API_KEY")
            # SDK 默认 600 秒超时；放宽到总时限之后，让总时限作为唯一的超时判定
            self._client = make_client().with_options(max_retries=0, timeout=self.deadline(model) + 30)
        attempts: list[dict] = []
        for k in range(self.run.s["max_retries"] + 1):
            reserved = self._reserve(model, body, body["max_output_tokens"])
            started = time.monotonic()
            try:
                resp = call_with_deadline(lambda: self._client.responses.create(**body), self.deadline(model))
            except (DeadlineExceeded, APITimeoutError) as e:     # 请求可能已在计费：记预留额，不自动重试
                cost = self._settle(model, reserved, None, sent=True)
                self._record(model, k, started, "timeout", None, cost)
                return {"status": "timeout", "content": None, "usage": None, "cost_usd": cost, "model": None,
                        "attempts": attempts + [{"error": str(e)}], "error": str(e)}
            except APIError as e:
                self._settle(model, reserved, None, sent=False)
                self._record(model, k, started, f"error:{type(e).__name__}", None, 0.0)
                attempts.append({"error": f"{type(e).__name__}: {str(e)[:300]}"})
                if _is_retryable(e) and k < self.run.s["max_retries"]:
                    self.sleep(4 * (k + 1))
                    continue
                return {"status": "api_error", "content": None, "usage": None, "cost_usd": 0.0, "model": None,
                        "attempts": attempts, "error": attempts[-1]["error"]}
            except BaseException:
                self._settle(model, reserved, None, sent=True)
                raise
            usage = resp.usage.model_dump(mode="json") if resp.usage else None
            cost = self._settle(model, reserved, usage, sent=True)
            text = resp.output_text or ""
            status = "truncated" if resp.status == "incomplete" else "valid" if text.strip() else "empty"
            self._record(model, k, started, status, usage, cost)
            return {"status": status, "content": text, "usage": usage, "cost_usd": cost, "model": resp.model,
                    "attempts": attempts, "error": None}
        raise AssertionError("unreachable")
