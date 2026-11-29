"""读取并校验 config/pilot2.yaml（Pilot 2 的生成实验配置）。配置里**不放任何密钥**，只放环境变量名。"""
from __future__ import annotations

from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict, model_validator

from core.common import CONFIG_V2_PATH, REPO_ROOT
from core.sampling import ALL_TEMPLATES
from core.schemas import ActionType
from generation.schemas_v2 import LEVELS


class _Cfg(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ExperimentCfg(_Cfg):
    experiment_id: str
    arms: list[str]
    target_levels: list[str]

    @model_validator(mode="after")
    def _check(self) -> "ExperimentCfg":
        if not set(self.arms) <= {"zero_shot", "few_shot"} or len(set(self.arms)) != len(self.arms) or not self.arms:
            raise ValueError("arms 必须是 zero_shot / few_shot 的非空不重复子集")
        if self.target_levels != [lv for lv in LEVELS if lv in self.target_levels] or not self.target_levels:
            raise ValueError(f"target_levels 必须是 {list(LEVELS)} 的有序非空子集")
        if not self.experiment_id.replace("_", "").replace("-", "").isalnum():
            raise ValueError("experiment_id 只能含字母、数字、下划线和连字符（用作目录名）")
        return self


class PathsCfg(_Cfg):
    knowledge: str
    demos: str
    output_root: str

    def resolve(self, name: str) -> Path:
        p = Path(getattr(self, name))
        return p if p.is_absolute() else REPO_ROOT / p


class GeneratorV2Cfg(_Cfg):
    provider: str
    model_id: str
    api_key_env: str
    max_retries: int
    max_output_tokens: int | None = None
    temperature: float | None = None


class AgentNames(_Cfg):
    masculine: list[str]
    feminine: list[str]


class SamplingV2Cfg(_Cfg):
    seed: int
    templates: list[str]
    agent_names: AgentNames
    action_types: list[str]
    max_shared_context_regenerations: int
    max_bundle_regenerations: int
    max_family_regenerations: int
    slot_overrides: dict[str, dict[str, str]]

    @model_validator(mode="after")
    def _check(self) -> "SamplingV2Cfg":
        bad = [t for t in self.templates if t not in ALL_TEMPLATES]
        if bad or not self.templates or len(set(self.templates)) != len(self.templates):
            raise ValueError(f"templates 必须是不重复的 {list(ALL_TEMPLATES)} 子集")
        bad_a = [a for a in self.action_types if a not in ActionType.__args__]      # type: ignore[attr-defined]
        if bad_a or not self.action_types:
            raise ValueError(f"action_types 非法: {bad_a}")
        for k in ("max_shared_context_regenerations", "max_bundle_regenerations", "max_family_regenerations"):
            if getattr(self, k) < 0:
                raise ValueError(f"{k} 不能为负")
        allowed = {"template_id", "setting_domain", "primary_action_type", "agent_name", "setting_label"}
        for fid, ov in self.slot_overrides.items():
            extra = set(ov) - allowed
            if extra:
                raise ValueError(f"slot_overrides[{fid}] 含不支持的键 {sorted(extra)}；允许 {sorted(allowed)}")
        return self


class DemoSelectionCfg(_Cfg):
    propose_bundles: list[str]
    generate_family: dict[str, list[str]]


class JudgeCfg(_Cfg):
    """材料质量 judge（与被测模型、答案评分 judge 分开）。优先使用不同模型家族、且不只用 generator。"""
    judge_id: str
    provider: str                           # openai | openrouter
    model_id: str
    api_key_env: str
    pinned_provider: str | None = None      # OpenRouter 后端服务商；null = 不固定（运行时会记录实际服务商）
    thinking: bool | None = None
    reasoning_effort: str | None = None     # low | medium | high（OpenRouter reasoning.effort；设置后优先于 thinking）
    temperature: float | None = None
    max_tokens: int = 8000                  # 含推理 token，推理型 judge 需要足够大
    structured_outputs: bool = False        # OpenRouter：是否请求 strict json_schema（否则 json_object + 本地校验）
    enabled: bool = True

    @model_validator(mode="after")
    def _check(self) -> "JudgeCfg":
        if self.provider not in ("openai", "openrouter"):
            raise ValueError("judge.provider 必须是 openai 或 openrouter")
        if self.reasoning_effort is not None and self.reasoning_effort not in ("low", "medium", "high"):
            raise ValueError("reasoning_effort 必须是 low / medium / high")
        if not self.judge_id.replace("_", "").replace("-", "").replace(".", "").isalnum():
            raise ValueError("judge_id 只能含字母数字和 _-.（用作目录名）")
        return self


class ReviewCfg(_Cfg):
    blind_seed: int = 20261129
    rubric: str = "evaluation_rubric_v0_1.md"
    workers: int = 1                        # 并行处理的（judge, 单元）数；每个调用文件独立，线程安全
    max_api_retries: int = 2
    max_parse_retries: int = 1              # 输出不满足 schema 时带反馈重试的次数（所有 judge 相同）
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    judges: list[JudgeCfg] = []

    @model_validator(mode="after")
    def _check(self) -> "ReviewCfg":
        ids = [j.judge_id for j in self.judges]
        if len(set(ids)) != len(ids):
            raise ValueError(f"judge_id 重复: {ids}")
        if self.workers < 1:
            raise ValueError("workers 必须 ≥ 1")
        return self

    def enabled_judges(self) -> list[JudgeCfg]:
        return [j for j in self.judges if j.enabled]


class PilotV2Config(_Cfg):
    experiment: ExperimentCfg
    paths: PathsCfg
    generator: GeneratorV2Cfg
    sampling: SamplingV2Cfg
    demo_selection: DemoSelectionCfg
    review: ReviewCfg = ReviewCfg()

    @model_validator(mode="after")
    def _check(self) -> "PilotV2Config":
        missing = [lv for lv in self.experiment.target_levels if lv not in self.demo_selection.generate_family]
        if missing and "few_shot" in self.experiment.arms:
            raise ValueError(f"demo_selection.generate_family 缺少等级 {missing}")
        return self


def load_config_v2(path: Path = CONFIG_V2_PATH) -> PilotV2Config:
    with open(path, "r", encoding="utf-8") as f:
        return PilotV2Config.model_validate(yaml.safe_load(f))
