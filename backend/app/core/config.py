from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import model_validator
from sqlalchemy.engine import URL


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_name: str = "Data Value Inference Engine"
    env: str = "dev"

    # DB: default sqlite for dev. A complete DB_* set takes precedence over DATABASE_URL.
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

    # Security
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]

    @model_validator(mode="after")
    def validate_production_security(self) -> "Settings":
        if self.env in ("prod", "staging", "production"):
            if self.secret_key == "super-secret-dev-key-change-in-prod":
                raise ValueError("SECRET_KEY must be changed in production environments")
            if self.signup_code == "engine-secret":
                raise ValueError("SIGNUP_CODE must be changed in production environments")
            if self.llm_provider == "openai" and (not self.llm_api_key or self.llm_api_key == "sk-demo"):
                raise ValueError("Valid LLM_API_KEY is required in production when using OpenAI provider")
            if not self.cors_origins or self.cors_origins == ["http://localhost:5173", "http://127.0.0.1:5173"] or "*" in self.cors_origins:
                raise ValueError("CORS_ORIGINS must be explicitly configured and restrictive in production")
        return self

    @property
    def resolved_database_url(self) -> str:
        if self.db_host and self.db_user and self.db_password and self.db_name:
            return (
                URL.create(
                    "postgresql+asyncpg",
                    username=self.db_user,
                    password=self.db_password,
                    host=self.db_host,
                    port=self.db_port,
                    database=self.db_name,
                ).render_as_string(hide_password=False)
            )
        return self.database_url


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
