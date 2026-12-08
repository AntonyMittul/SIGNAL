from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "SIGNAL API"
    database_url: str = "postgresql+psycopg://signal:signal@localhost:5432/signal"
    frontend_origin: str = "http://localhost:5173"
    gdelt_api_url: str = "https://api.gdeltproject.org/api/v2/doc/doc"
    gdelt_max_records: int = 50
    gdelt_timespan: str = "7d"
    gdelt_request_interval: float = 5.0
    gemini_api_key: str | None = None
    gemini_model: str = "gemini-2.5-flash"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
