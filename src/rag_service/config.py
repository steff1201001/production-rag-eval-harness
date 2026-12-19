"""Application configuration loaded from environment variables."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import AliasChoices, Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

PACKAGE_ROOT = Path(__file__).resolve().parent
REPO_ROOT = PACKAGE_ROOT.parents[1]


class Settings(BaseSettings):
    """Runtime settings. RAG_* variables override defaults; OpenAI keys are optional."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        populate_by_name=True,
    )

    app_name: str = Field(default="Northbridge Policy RAG", alias="RAG_APP_NAME")
    app_version: str = Field(default="1.0.0", alias="RAG_APP_VERSION")
    log_level: str = Field(default="INFO", alias="RAG_LOG_LEVEL")
    data_dir: Path = Field(default=REPO_ROOT / "data", alias="RAG_DATA_DIR")
    policies_dir: Path | None = Field(default=None, alias="RAG_POLICIES_DIR")
    golden_path: Path | None = Field(default=None, alias="RAG_GOLDEN_PATH")
    reports_dir: Path = Field(default=REPO_ROOT / "reports", alias="RAG_REPORTS_DIR")
    audit_log_path: Path = Field(
        default=REPO_ROOT / "logs" / "audit.jsonl",
        alias="RAG_AUDIT_LOG_PATH",
    )
    top_k: int = Field(default=4, ge=1, le=10, alias="RAG_TOP_K")
    max_question_chars: int = Field(default=2000, ge=16, alias="RAG_MAX_QUESTION_CHARS")
    host: str = Field(default="0.0.0.0", alias="RAG_HOST")
    port: int = Field(default=8000, alias="RAG_PORT")
    openai_api_key: str | None = Field(
        default=None,
        validation_alias=AliasChoices("RAG_OPENAI_API_KEY", "OPENAI_API_KEY"),
    )
    openai_model: str = Field(
        default="gpt-4o-mini",
        validation_alias=AliasChoices("RAG_OPENAI_MODEL", "OPENAI_MODEL"),
    )
    openai_base_url: str = Field(
        default="https://api.openai.com/v1",
        validation_alias=AliasChoices("RAG_OPENAI_BASE_URL", "OPENAI_BASE_URL"),
    )
    openai_timeout_seconds: float = Field(default=30.0, alias="RAG_OPENAI_TIMEOUT_SECONDS")
    input_cost_per_million: float = Field(default=0.15, alias="RAG_INPUT_COST_PER_MILLION")
    output_cost_per_million: float = Field(default=0.60, alias="RAG_OUTPUT_COST_PER_MILLION")
    local_model_name: str = Field(default="local-extractive-v1", alias="RAG_LOCAL_MODEL_NAME")
    judge_model_name: str = Field(default="local-faithfulness-judge-v1", alias="RAG_JUDGE_MODEL_NAME")

    @field_validator("openai_api_key", mode="before")
    @classmethod
    def empty_key_to_none(cls, value: object) -> object:
        if isinstance(value, str) and not value.strip():
            return None
        return value

    @property
    def resolved_policies_dir(self) -> Path:
        return self.policies_dir or (self.data_dir / "policies")

    @property
    def resolved_golden_path(self) -> Path:
        return self.golden_path or (self.data_dir / "golden_dataset.json")

    @property
    def llm_enabled(self) -> bool:
        return bool(self.openai_api_key)

    @property
    def generation_model(self) -> str:
        return self.openai_model if self.llm_enabled else self.local_model_name

    @property
    def active_judge_model(self) -> str:
        return self.openai_model if self.llm_enabled else self.judge_model_name


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


def reset_settings_cache() -> None:
    get_settings.cache_clear()
