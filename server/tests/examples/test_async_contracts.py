"""Executable conventions: sessions, transactions, loading, lifespans and deadlines."""

import asyncio
from pathlib import Path

import pytest
from httpx import ASGITransport, AsyncClient
from pydantic import BaseModel, ConfigDict
from sqlalchemy import ForeignKey, select, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, selectinload

from app.config import Settings
from app.features.auth.models import User
from app.features.health.service import HealthService
from app.lib.database import SessionFactory, build_engine, build_session_factory, session_scope
from app.main import create_app


async def test_each_concurrent_task_owns_a_session(session_factory: SessionFactory) -> None:
    sessions = []
    both_entered = asyncio.Event()

    async def read() -> None:
        async with session_factory() as session:
            sessions.append(session)
            if len(sessions) == 2:
                both_entered.set()
            await both_entered.wait()
            assert await session.scalar(text("SELECT 1")) == 1

    async with asyncio.timeout(5), asyncio.TaskGroup() as group:
        group.create_task(read())
        group.create_task(read())
    assert sessions[0] is not sessions[1]


@pytest.mark.parametrize("outcome", ["commit", "error", "cancel"])
async def test_transaction_ownership(session_factory: SessionFactory, outcome: str) -> None:
    async def write() -> None:
        async with session_scope(session_factory) as session:
            session.add(
                User(id="transaction", email="transaction@example.com", hashed_password="unused")
            )
            await session.flush()
            if outcome == "error":
                raise ValueError("rollback")
            if outcome == "cancel":
                raise asyncio.CancelledError

    if outcome == "commit":
        await write()
    else:
        with pytest.raises(ValueError if outcome == "error" else asyncio.CancelledError):
            await write()
    async with session_factory() as session:
        user = await session.get(User, "transaction")
        assert (user is not None) == (outcome == "commit")


class ExampleBase(DeclarativeBase):
    pass


class Parent(ExampleBase):
    __tablename__ = "example_parents"
    id: Mapped[int] = mapped_column(primary_key=True)
    children: Mapped[list["Child"]] = relationship(lazy="raise")


class Child(ExampleBase):
    __tablename__ = "example_children"
    id: Mapped[int] = mapped_column(primary_key=True)
    parent_id: Mapped[int] = mapped_column(ForeignKey("example_parents.id"))


class ChildOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int


class ParentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    children: list[ChildOut]


async def test_eager_loading_before_detachment(tmp_path: Path) -> None:
    engine = build_engine(f"sqlite+aiosqlite:///{tmp_path / 'example.db'}")
    factory = build_session_factory(engine)
    try:
        async with engine.begin() as connection:
            await connection.run_sync(ExampleBase.metadata.create_all)
        async with session_scope(factory) as session:
            session.add(Parent(id=1, children=[Child(id=2)]))
        async with factory() as session:
            parent = await session.scalar(select(Parent).options(selectinload(Parent.children)))
            assert parent is not None
            response = ParentOut.model_validate(parent)
        assert response.model_dump() == {"id": 1, "children": [{"id": 2}]}
        assert ParentOut.model_validate(parent) == response
    finally:
        await engine.dispose()


async def test_http_client_enters_lifespan(tmp_path: Path) -> None:
    settings = Settings(
        _env_file=None,
        environment="test",
        database_url=f"sqlite+aiosqlite:///{tmp_path / 'http.db'}",
    )
    app = create_app(settings=settings)
    async with (
        app.router.lifespan_context(app),
        AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client,
    ):
        response = await client.post(
            "/api/v1/auth/register",
            json={"email": "lifespan@example.com", "password": "Password123"},
        )
        assert response.status_code == 201
    assert (tmp_path / "http.db").exists()


@pytest.mark.parametrize("cancel", [False, True])
async def test_probe_deadline_and_cancellation(
    session_factory: SessionFactory, cancel: bool
) -> None:
    entered = asyncio.Event()
    cleaned = asyncio.Event()

    class SlowHealth(HealthService):
        async def _select_one(self) -> object:
            try:
                entered.set()
                await asyncio.sleep(10)
            finally:
                cleaned.set()
            return 1

    service = SlowHealth(version="test", environment="test", session_factory=session_factory)
    pending = asyncio.create_task(service.check())
    await entered.wait()
    if cancel:
        pending.cancel()
        with pytest.raises(asyncio.CancelledError):
            await pending
    else:
        async with asyncio.timeout(5):
            result = await pending
        assert result.status == "degraded"
        assert result.services["database"].message == "Database probe timed out"
    assert cleaned.is_set()
