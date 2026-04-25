from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class BotSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    bot_token: str = ""
    webapp_url: str = ""
    bot_username: str = ""
    api_base_url: str = "http://localhost:8000"


settings = BotSettings()
