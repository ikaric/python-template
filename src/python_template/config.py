"""Application configuration via environment variables.

Settings are loaded from the environment (and a `.env` file in the working
directory, if present) using pydantic-settings. See env.example for the full
list of available variables.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="PYTHON_TEMPLATE_",
        extra="ignore",
    )

    # Runtime
    host: str = Field(default="127.0.0.1", description="API server host")
    port: int = Field(default=8000, description="API server port")
    reload: bool = Field(default=False, description="Auto-reload on code changes")

    # CORS (empty list disables the middleware).
    # Complex types are parsed from JSON, e.g.:
    #   PYTHON_TEMPLATE_CORS_ORIGINS='["http://localhost:3000"]'
    cors_origins: list[str] = Field(
        default_factory=list, description="Allowed CORS origins"
    )

    # Logging
    log_level: Literal["debug", "info", "warning", "error", "critical"] = Field(
        default="info", description="Logging level"
    )
    log_format: Literal["json", "pretty"] = Field(
        default="json", description="Log output format"
    )

    # Debugger (for Docker dev)
    debugpy: bool = Field(default=False, description="Enable debugpy")
    debugpy_host: str = Field(default="0.0.0.0", description="Debugpy listen host")
    debugpy_port: int = Field(default=5678, description="Debugpy listen port")
    debugpy_wait: bool = Field(
        default=False, description="Wait for debugger to attach before starting"
    )


@lru_cache
def get_settings() -> Settings:
    """Return the application settings (cached).

    Using an accessor instead of a module-level instance keeps imports free of
    side effects and lets tests override settings:

        get_settings.cache_clear()  # re-read the environment
    """
    return Settings()
