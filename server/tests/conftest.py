"""Shared fixtures: test settings, an in-memory database and the in-process client.

Everything is wired through `create_app(...)` overrides - no module globals are patched.
"""

from collections.abc import AsyncIterator

import pytest
from httpx import ASGITransport, AsyncClient

from app.config import Settings, load_settings
from app.lib.database import SessionFactory, build_engine, build_session_factory, create_schema
from app.main import create_app

TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture
def settings() -> Settings:
    """Settings for the test environment, independent of any `.env` file."""
    return load_settings(
        _env_file=None,
        environment="test",
        database_url=TEST_DATABASE_URL,
        secret_key="test-secret-" + "0" * 21,
        log_level="ERROR",
        access_token_expire_minutes=5,
    )


@pytest.fixture
async def session_factory(settings: Settings) -> AsyncIterator[SessionFactory]:
    """A fresh in-memory schema per test."""
    engine = build_engine(settings.database_url)
    await create_schema(engine)
    yield build_session_factory(engine)
    await engine.dispose()


@pytest.fixture
async def client(settings: Settings, session_factory: SessionFactory) -> AsyncIterator[AsyncClient]:
    """In-process ASGI client over an app built with the test dependencies."""
    app = create_app(settings=settings, session_factory=session_factory)
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


@pytest.fixture
def user_payload() -> dict[str, str]:
    """A valid registration body."""
    return {"email": "jane@example.com", "password": "Password123", "full_name": "Jane Doe"}
