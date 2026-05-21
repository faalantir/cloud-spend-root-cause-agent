from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    agent_mode: Literal["fixture", "live"] = "fixture"
    aws_region: str = "eu-west-2"
    fixture_dir: Path = Path("fixtures/incidents")

    anthropic_api_key: str | None = None
    claude_model: str = "claude-sonnet-4-6"

    max_tool_calls: int = 12

    # Optional. Leave unset unless you want local cost estimates.
    # Prices change over time, so keep these configurable instead of hard-coding.
    anthropic_input_usd_per_1m_tokens: float | None = None
    anthropic_output_usd_per_1m_tokens: float | None = None
    anthropic_cache_creation_usd_per_1m_tokens: float | None = None
    anthropic_cache_read_usd_per_1m_tokens: float | None = None


settings = Settings()