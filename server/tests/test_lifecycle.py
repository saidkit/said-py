"""Composition roots dispose owned engines, never caller-owned engines."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from sqlalchemy import Engine, event

from app.config import Settings
from app.lib.database import SessionFactory
from app.main import create_app
from app.mcp_server import build_server


@pytest.fixture
def disposed_engines() -> Iterator[list[Engine]]:
    disposed: list[Engine] = []
    listener = disposed.append
    event.listen(Engine, "engine_disposed", listener)
    try:
        yield disposed
    finally:
        event.remove(Engine, "engine_disposed", listener)


@pytest.mark.parametrize("fail_inside", [False, True])
async def test_http_disposes_owned_engine(
    settings: Settings, tmp_path: Path, disposed_engines: list[Engine], fail_inside: bool
) -> None:
    settings.database_url = f"sqlite+aiosqlite:///{tmp_path / 'owned.db'}"
    app = create_app(settings=settings)
    try:
        async with app.router.lifespan_context(app):
            assert not disposed_engines
            if fail_inside:
                raise RuntimeError("lifespan body failure")
    except RuntimeError:
        assert fail_inside
    assert len(disposed_engines) == 1


async def test_http_disposes_after_startup_failure(
    settings: Settings, tmp_path: Path, disposed_engines: list[Engine]
) -> None:
    settings.database_url = f"sqlite+aiosqlite:///{tmp_path / 'absent' / 'db.sqlite'}"
    app = create_app(settings=settings)
    from sqlalchemy.exc import OperationalError

    with pytest.raises(OperationalError):
        async with app.router.lifespan_context(app):
            pytest.fail("startup unexpectedly succeeded")
    assert len(disposed_engines) == 1


async def test_http_preserves_external_engine(
    settings: Settings, session_factory: SessionFactory, disposed_engines: list[Engine]
) -> None:
    app = create_app(settings=settings, session_factory=session_factory)
    async with app.router.lifespan_context(app):
        pass
    assert not disposed_engines


@pytest.mark.parametrize("fail_inside", [False, True])
async def test_mcp_disposes_owned_engine(
    settings: Settings, tmp_path: Path, disposed_engines: list[Engine], fail_inside: bool
) -> None:
    settings.database_url = f"sqlite+aiosqlite:///{tmp_path / 'mcp-owned.db'}"
    server = build_server(settings=settings)
    assert server.settings.lifespan is not None
    try:
        async with server.settings.lifespan(server):
            await server.call_tool("health_check", {})
            assert not disposed_engines
            if fail_inside:
                raise RuntimeError("MCP lifespan body failure")
    except RuntimeError:
        assert fail_inside
    assert len(disposed_engines) == 1


async def test_mcp_preserves_external_engine(
    settings: Settings, session_factory: SessionFactory, disposed_engines: list[Engine]
) -> None:
    server = build_server(settings=settings, session_factory=session_factory)
    if server.settings.lifespan is not None:
        async with server.settings.lifespan(server):
            await server.call_tool("health_check", {})
    assert not disposed_engines
