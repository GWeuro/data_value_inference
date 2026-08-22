from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import model_validator
from sqlalchemy.engine import URL
from pathlib import Path


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_name: str = "Data Value Inference Engine"
    env: str = "dev"
    runtime_role: str = "web"

    # DB: default sqlite for dev. A complete DB_* set takes precedence over DATABASE_URL.
    database_url: str = "sqlite+aiosqlite:///./dev.db"
    dvi_migration_database_url: str | None = None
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

    # Governed model capabilities (disabled by default; workers use the same database).
    model_capabilities_enabled: bool = False
    predictive_champion_enabled: bool = False
    tabular_challenger_enabled: bool = False
    causal_capabilities_enabled: bool = False
    model_shadow_enabled: bool = False
    model_operator_users: str = ""
    model_contract_root: str = "./model_contracts"
    model_evidence_root: str = "./model_evidence"
    model_artifact_root: str = "./model_artifacts"
    model_job_max_attempts: int = 2
    model_job_timeout_seconds: int = 3600
    model_worker_stale_seconds: int = 900
    model_worker_poll_seconds: float = 5.0

    # Auth
    secret_key: str = "super-secret-dev-key-change-in-prod"
    signup_code: str = "engine-secret"
    access_token_ttl_seconds: int = 3600
    refresh_token_rolling_days: int = 30
    refresh_token_absolute_days: int = 90
    refresh_cookie_name: str = "__Host-dvi_refresh"
    refresh_cookie_secure: bool = True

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
            if self.model_capabilities_enabled or self.causal_capabilities_enabled:
                if not self.model_operator_user_set:
                    raise ValueError("MODEL_OPERATOR_USERS is required when model capabilities are enabled")
                for name, value in (
                    ("MODEL_CONTRACT_ROOT", self.model_contract_root),
                    ("MODEL_EVIDENCE_ROOT", self.model_evidence_root),
                    ("MODEL_ARTIFACT_ROOT", self.model_artifact_root),
                ):
                    if not Path(value).is_absolute():
                        raise ValueError(f"{name} must be an absolute path in production")
        if self.runtime_role == "model-worker":
            for name, value in (
                ("MODEL_CONTRACT_ROOT", self.model_contract_root),
                ("MODEL_EVIDENCE_ROOT", self.model_evidence_root),
                ("MODEL_ARTIFACT_ROOT", self.model_artifact_root),
            ):
                if not Path(value).is_absolute():
                    raise ValueError(f"{name} must be an absolute path for model workers")
        if (
            self.predictive_champion_enabled
            or self.tabular_challenger_enabled
            or self.model_shadow_enabled
        ) and not self.model_capabilities_enabled:
            raise ValueError("predictive model feature flags require MODEL_CAPABILITIES_ENABLED")
        if self.model_job_max_attempts < 1:
            raise ValueError("MODEL_JOB_MAX_ATTEMPTS must be at least 1")
        if self.model_job_timeout_seconds < 30:
            raise ValueError("MODEL_JOB_TIMEOUT_SECONDS must be at least 30")
        if self.model_worker_stale_seconds < 60:
            raise ValueError("MODEL_WORKER_STALE_SECONDS must be at least 60")
        if self.model_worker_poll_seconds <= 0:
            raise ValueError("MODEL_WORKER_POLL_SECONDS must be positive")
        return self

    @property
    def model_operator_user_set(self) -> set[str]:
        return {item.strip() for item in self.model_operator_users.split(",") if item.strip()}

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
