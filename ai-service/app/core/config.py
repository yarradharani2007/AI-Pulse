"""Validate AI service settings at startup."""

from pathlib import Path
from typing import Literal

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

REPO_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=REPO_ROOT / ".env",
        env_file_encoding="utf-8-sig",
        extra="ignore",  # Other services may share the root .env file.
        str_strip_whitespace=True,
        hide_input_in_errors=True,
    )

    app_name: str = Field(default="AI Pulse AI Service", min_length=1)
    app_env: Literal["development", "test", "staging", "production"] = "development"
    debug: bool = False
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"

    @model_validator(mode="after")
    def validate_debug_mode(self) -> "Settings":
        if self.debug and self.app_env == "production":
            raise ValueError("DEBUG must be disabled in production")
        return self
