from functools import lru_cache
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Data Value Inference Engine"
    env: str = "dev"

    # DB: default sqlite for dev, can be overridden to Postgres
    database_url: str = "sqlite+aiosqlite:///./dev.db"

    # LLM
    llm_provider: str = "mock"  # mock | openai
    llm_base_url: str | None = None
    llm_api_key: str | None = None
    llm_model: str = "gpt-4.1-mini"
    llm_timeout_seconds: int = 30
    llm_max_retries: int = 1
    llm_temperature: float = 0.3

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
