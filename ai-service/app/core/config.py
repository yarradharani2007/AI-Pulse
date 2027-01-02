"""Validate AI service settings at startup."""

from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

REPO_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(REPO_ROOT / ".env", REPO_ROOT / "ai-service" / ".env"),
        env_file_encoding="utf-8-sig",
        extra="ignore",  # Other services may share the root .env file.
        str_strip_whitespace=True,
        hide_input_in_errors=True,
    )

    app_name: str = Field(default="AI Pulse AI Service", min_length=1)
    app_env: Literal["development", "test", "staging", "production"] = "development"
    debug: bool = False
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"

    database_url: SecretStr | None = None
    llm_provider: Literal["mock", "openai"] = "mock"
    openai_api_key: SecretStr | None = None
    openai_model: str = Field(default="gpt-4o-mini", min_length=1)
    embedding_mode: Literal["local", "fixture"] = "local"

    @model_validator(mode="after")
    def validate_runtime(self) -> "Settings":
        if self.debug and self.app_env == "production":
            raise ValueError("DEBUG must be disabled in production")
        if self.llm_provider == "openai" and not self.openai_api_key:
            raise ValueError("OpenAI provider requires OPENAI_API_KEY")
        if self.app_env == "production" and self.embedding_mode == "fixture":
            raise ValueError("Fixture embeddings are for tests only")
        if self.app_env == "production" and not self.database_url:
            raise ValueError("Production requires DATABASE_URL")
        return self
