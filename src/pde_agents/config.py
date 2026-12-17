from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    llm_provider: str = "mock"
    llm_model: str = "gpt-4o-mini"
    llm_base_url: str | None = None
    local_api_key: str | None = None

    openai_api_key: str | None = None
    openrouter_api_key: str | None = None
    groq_api_key: str | None = None
    anthropic_api_key: str | None = None

    random_seed: int = 42
    max_tokens: int = 1024
    temperature: float = 0.2


def load_yaml_config(path: Path | None = None) -> dict[str, Any]:
    cfg_path = path or (ROOT / "configs" / "default.yaml")
    with cfg_path.open(encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def load_settings() -> Settings:
    return Settings()
