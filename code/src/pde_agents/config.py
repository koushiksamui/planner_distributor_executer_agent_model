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

    # mock | huggingface | openai | openrouter | groq | anthropic | local
    llm_provider: str = "huggingface"
    llm_model: str = "mistralai/Mistral-7B-Instruct-v0.3"
    llm_base_url: str | None = None
    local_api_key: str | None = None

    openai_api_key: str | None = None
    openrouter_api_key: str | None = None
    groq_api_key: str | None = None
    anthropic_api_key: str | None = None

    # Hugging Face local inference
    hf_device: str = "cuda:0"
    hf_dtype: str = "float16"  # float16 | bfloat16 | float32 | auto
    hf_load_in_4bit: bool = True
    hf_load_in_8bit: bool = False
    hf_trust_remote_code: bool = False
    hf_max_new_tokens: int = 512
    hf_cache_dir: str | None = None

    random_seed: int = 42
    max_tokens: int = 1024
    temperature: float = 0.2


def load_yaml_config(path: Path | None = None) -> dict[str, Any]:
    cfg_path = path or (ROOT / "configs" / "default.yaml")
    with cfg_path.open(encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def load_settings() -> Settings:
    return Settings()
