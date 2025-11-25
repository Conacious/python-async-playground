from __future__ import annotations

from typing import List, Optional
from pydantic import AnyHttpUrl
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment / .env file."""

    # Tell pydantic-settings where to load from and which prefix to use
    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="ASYNC_PLAYGROUND_",
        extra="ignore",  # ignore unknown env vars
    )

    # HTTP-related config
    http_timeout: float = 10.0
    http_max_concurrent: int = 5
    http_global_timeout: Optional[float] = None

    # Logging
    log_level: str = "INFO"

    # Optional: default URLs for demos / API
    default_urls: Optional[List[AnyHttpUrl]] = None


# Single global settings instance, created at import time
settings = Settings()
