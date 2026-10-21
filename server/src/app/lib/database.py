"""Database engine and session-factory builders (SQLAlchemy 2 async).

Built once in a composition root; services receive the session factory through
their constructor. No module-level engine.
"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from sqlalchemy import MetaData, text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.pool import StaticPool

NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}

SCHEMA_LOCK_ID = 0x736169647079
SCHEMA_LOCK_TIMEOUT = "30s"

SessionFactory = async_sessionmaker[AsyncSession]


class Base(DeclarativeBase):
    """Declarative base every feature's models extend."""

    metadata = MetaData(naming_convention=NAMING_CONVENTION)


def build_engine(url: str, *, echo: bool = False) -> AsyncEngine:
    """Create the async engine; an in-memory SQLite URL shares one connection."""
    if url.endswith(":memory:"):
        return create_async_engine(
            url,
            echo=echo,
            hide_parameters=True,
            poolclass=StaticPool,
            connect_args={"check_same_thread": False},
        )
    return create_async_engine(url, echo=echo, hide_parameters=True, pool_pre_ping=True)


def build_session_factory(engine: AsyncEngine) -> SessionFactory:
    """Create the session factory bound to an engine."""
    return async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def create_schema(engine: AsyncEngine) -> None:
    """Create tables; serialize PostgreSQL replicas in the same transaction."""
    async with engine.begin() as conn:
        if engine.dialect.name == "postgresql":
            await conn.execute(
                text("SELECT set_config('lock_timeout', :timeout, true)"),
                {"timeout": SCHEMA_LOCK_TIMEOUT},
            )
            await conn.execute(text("SELECT pg_advisory_xact_lock(:key)"), {"key": SCHEMA_LOCK_ID})
        await conn.run_sync(Base.metadata.create_all)


@asynccontextmanager
async def session_scope(factory: SessionFactory) -> AsyncIterator[AsyncSession]:
    """A unit of work: commit on success, roll back on error."""
    async with factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
