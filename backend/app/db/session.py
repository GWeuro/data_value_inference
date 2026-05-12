from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase
import asyncpg

from ..core.config import settings


class Base(DeclarativeBase):
    pass


if settings.db_host and settings.db_user and settings.db_password and settings.db_name:
    async def _connect_postgres():
        return await asyncpg.connect(
            host=settings.db_host,
            port=settings.db_port,
            user=settings.db_user,
            password=settings.db_password,
            database=settings.db_name,
        )

    engine = create_async_engine(
        "postgresql+asyncpg://",
        async_creator=_connect_postgres,
        echo=False,
        future=True,
    )
else:
    engine = create_async_engine(settings.resolved_database_url, echo=False, future=True)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


async def get_session() -> AsyncSession:
    async with SessionLocal() as session:
        yield session
