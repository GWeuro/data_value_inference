from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_name: str = "Data Value Inference Engine"
    env: str = "dev"

    # DB: default sqlite for dev, can be overridden to Postgres
    database_url: str = "sqlite+aiosqlite:///./dev.db"
    db_host: str | None = None
    db_port: int = 5432
    db_user: str | None = None
    db_password: str | None = None
    db_name: str | None = None

    # LLM
    llm_provider: str = "mock"  # mock | openai
    llm_base_url: str | None = None
    llm_api_key: str | None = None
    llm_model: str = "gpt-4.1-mini"
    llm_timeout_seconds: int = 30
    llm_max_retries: int = 1
    llm_temperature: float = 0.3
    llm_max_tokens: int = 2048

    # Scenario plugins
    enabled_scenarios: str = "base"

    # Auth
    secret_key: str = "super-secret-dev-key-change-in-prod"
    signup_code: str = "engine-secret"

    @property
    def resolved_database_url(self) -> str:
        if self.db_host and self.db_user and self.db_password and self.db_name:
            return str(
                URL.create(
                    "postgresql+asyncpg",
                    username=self.db_user,
                    password=self.db_password,
                    host=self.db_host,
                    port=self.db_port,
                    database=self.db_name,
                )
            )
        return self.database_url


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
