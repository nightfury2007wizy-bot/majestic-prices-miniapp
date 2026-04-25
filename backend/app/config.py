from __future__ import annotations

import os

from pydantic_settings import BaseSettings, SettingsConfigDict


def _default_database_url() -> str:
    # When running on Fly.io the deploy tool mounts a persistent volume at
    # /data. Use it for SQLite so the DB survives restarts. Fall back to a
    # local dev.db file otherwise.
    if os.path.isdir("/data") and os.access("/data", os.W_OK):
        return "sqlite+aiosqlite:////data/app.db"
    return "sqlite+aiosqlite:///./dev.db"


class Settings(BaseSettings):
    """Runtime configuration for the backend.

    Values come from environment variables (or a local .env in dev).
    """

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    bot_token: str = ""
    database_url: str = ""
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    cors_origins: str = "http://localhost:5173,https://dist-bghdixzu.devinapps.com"
    admin_tokens: str = "dev-admin-token"
    initdata_max_age_seconds: int = 86_400
    auto_seed: bool = True

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def admin_tokens_set(self) -> set[str]:
        return {t.strip() for t in self.admin_tokens.split(",") if t.strip()}


settings = Settings()
if not settings.database_url:
    settings.database_url = _default_database_url()
