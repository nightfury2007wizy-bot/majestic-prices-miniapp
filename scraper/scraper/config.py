from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class ScraperSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    api_base_url: str = "http://localhost:8000"
    admin_token: str = "dev-admin-token"
    scraper_cron: str = "0 */6 * * *"  # every 6 hours
    scraper_sources: str = "stub"

    @property
    def sources_list(self) -> list[str]:
        return [s.strip() for s in self.scraper_sources.split(",") if s.strip()]


settings = ScraperSettings()
