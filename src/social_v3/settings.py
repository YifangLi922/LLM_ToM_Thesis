"""读取 config/v3.yaml 中造题请求以外的设置，以及运行目录与 JSONL 追加。"""
from __future__ import annotations

import json
import threading
from pathlib import Path
from typing import Any

import yaml

from core.common import REPO_ROOT, canonical_json, now_iso, read_jsonl, sha256_text
from social_v3.generation_request import CONFIG_PATH

_LOCK = threading.Lock()


class StageError(RuntimeError):
    """前置条件不满足；消息直接给用户看。"""


def load_settings(path: Path = CONFIG_PATH) -> dict[str, Any]:
    s = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    roles = [("generator", s["generator"]["model_id"])] + [("judge", j["model"]) for j in s["judges"]]
    roles += [("evaluated", m["model"]) for m in s["evaluated"]]
    seen: dict[str, str] = {}
    for role, model in roles:
        if seen.setdefault(model, role) != role:
            raise StageError(f"同一模型不得跨角色：{model}（{seen[model]} 与 {role}）")
    s["generator_model"] = s["generator"]["model_id"]     # 网关据此给造题请求单独的总时限
    return s


def digest(obj: Any) -> str:
    return sha256_text(canonical_json(obj))[:16]


def append(path: Path, row: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with _LOCK, open(path, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps({"at": now_iso(), **row}, ensure_ascii=False) + "\n")


def rows(path: Path) -> list[dict[str, Any]]:
    with _LOCK:       # 并发时不读到写了一半的行
        return read_jsonl(path) if path.exists() else []


class Run:
    """一次运行的目录。所有产出都在 runs/social_v3/<run_id>/。"""

    def __init__(self, settings: dict[str, Any], run_id: str, root: Path | None = None):
        self.s = settings
        self.dir = (root or REPO_ROOT / settings["runs_dir"]) / run_id

    def __getattr__(self, name: str) -> Path:
        files = {"screening": "screening.csv", "locked": "locked_facts.jsonl", "generations": "generations.jsonl",
                 "reviews": "reviews.jsonl", "queue": "review_queue.csv", "readable": "readable", "frozen": "frozen",
                 "ledger": "ledger.jsonl", "responses": "responses.jsonl", "manual": "manual_labels.csv",
                 "scores": "scores", "holds": "holds.jsonl", "decision_history": "decision_history.jsonl", "calibration": "calibration", "preflight": "preflight.jsonl"}
        if name not in files:
            raise AttributeError(name)
        return self.dir / files[name]
