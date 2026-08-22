import asyncio
from logging.config import fileConfig

from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config

from alembic import context

# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config

# Interpret the config file for Python logging.
# This line sets up loggers basically.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

import sys
from pathlib import Path

# Add backend directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.db.session import Base
# Make sure models are imported so metadata is populated
from app.models.job import InferenceJob, RawField
from app.models.llm import InferenceResult
from app.models.user import RefreshSession, User
from app.models.project import Project, BusinessBrief
from app.models.opportunity import OpportunityCard, BusinessObject
from app.models.valuation import DataGap, ValuationVariable
from app.models.report import Report, AssetVersion
from app.models.alpha import (
    AssetDisposition,
    CausalHypothesis,
    DataField,
    DataSource,
    FieldRequirement,
    FieldTagSuggestion,
    LLMRun,
    OperationAudit,
    PromptVersion,
    Review,
    Rule,
    RuleRun,
    SemanticTag,
    SimulationRun,
    ValueEstimate,
)
from app.models.evidence import CausalRun, EvidenceArtifact, ModelRun
from app.core.config import settings

target_metadata = Base.metadata


def migration_database_url() -> str:
    """Allow an explicit migration-only URL to override application DB_* settings."""
    return settings.dvi_migration_database_url or settings.resolved_database_url


# other values from the config, defined by the needs of env.py,
# can be acquired:
# my_important_option = config.get_main_option("my_important_option")
# ... etc.


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.

    """
    url = migration_database_url()
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
        render_as_batch=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        compare_type=True,
        render_as_batch=True,
    )

    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    """In this scenario we need to create an Engine
    and associate a connection with the context.

    """

    ini_section = config.get_section(config.config_ini_section, {})
    ini_section["sqlalchemy.url"] = migration_database_url()

    connectable = async_engine_from_config(
        ini_section,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode."""

    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
