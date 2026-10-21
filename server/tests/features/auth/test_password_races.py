"""Real database races, without sharing an in-memory SQLite connection."""

import asyncio
import subprocess
import threading
from collections.abc import AsyncIterator
from pathlib import Path

import bcrypt
import pytest
from sqlalchemy import select, update

from app.features.auth.models import User
from app.features.auth.service import AuthService
from app.lib.database import (
    SessionFactory,
    build_engine,
    build_session_factory,
    create_schema,
    session_scope,
)
from app.lib.errors import AppError

PASSWORD = "Password123"


@pytest.fixture(params=["sqlite", "postgres"])
async def race_sessions(
    request: pytest.FixtureRequest, tmp_path: Path
) -> AsyncIterator[SessionFactory]:
    container: str | None = None
    url = f"sqlite+aiosqlite:///{tmp_path / 'race.db'}"
    if request.param == "postgres":
        if not request.config.getoption("--postgres"):
            pytest.skip("requires --postgres and Docker")
        container = subprocess.check_output(
            [
                "docker",
                "run",
                "--rm",
                "-d",
                "-e",
                "POSTGRES_HOST_AUTH_METHOD=trust",
                "-p",
                "127.0.0.1::5432",
                "postgres:16-alpine",
            ],
            text=True,
            timeout=60,
        ).strip()
    engine = None
    try:
        if container:
            for _ in range(100):
                ready = subprocess.run(
                    [
                        "docker",
                        "exec",
                        container,
                        "pg_isready",
                        "-h",
                        "127.0.0.1",
                        "-U",
                        "postgres",
                    ],
                    capture_output=True,
                    timeout=10,
                )
                if ready.returncode == 0:
                    break
                await asyncio.sleep(0.1)
            else:
                pytest.fail("PostgreSQL startup timed out")
            port = (
                subprocess.check_output(
                    ["docker", "port", container, "5432/tcp"], text=True, timeout=10
                )
                .strip()
                .rsplit(":", 1)[1]
            )
            url = f"postgresql+asyncpg://postgres@127.0.0.1:{port}/postgres"
        engine = build_engine(url)
        await create_schema(engine)
        factory = build_session_factory(engine)
        async with session_scope(factory) as session:
            session.add(
                User(
                    id="race",
                    email="race@example.com",
                    hashed_password=bcrypt.hashpw(
                        PASSWORD.encode(), bcrypt.gensalt(rounds=4)
                    ).decode(),
                )
            )
        yield factory
    finally:
        if engine:
            await engine.dispose()
        if container:
            subprocess.run(
                ["docker", "rm", "-f", container], check=True, capture_output=True, timeout=30
            )


async def test_two_legacy_logins(race_sessions: SessionFactory) -> None:
    barrier = threading.Barrier(2, timeout=5)

    class RacingAuth(AuthService):
        def _verify_and_upgrade(
            self, password: str, hashed: str, active: bool
        ) -> tuple[bool, str | None]:
            result = super()._verify_and_upgrade(password, hashed, active)
            if hashed.startswith("$2b$"):
                barrier.wait()
            return result

    service = RacingAuth(race_sessions, secret_key="x" * 32)
    async with asyncio.timeout(10):
        users = await asyncio.gather(
            *(service.authenticate("race@example.com", PASSWORD) for _ in range(2))
        )
    assert [user.id for user in users] == ["race", "race"]
    async with race_sessions() as session:
        hashed = await session.scalar(select(User.hashed_password))
    assert hashed and hashed.startswith("$argon2id$")
    assert service.verify_password(PASSWORD, hashed)


async def test_replacement_during_upgrade(race_sessions: SessionFactory) -> None:
    verified = threading.Event()
    release = threading.Event()

    class PausedAuth(AuthService):
        def _verify_and_upgrade(
            self, password: str, hashed: str, active: bool
        ) -> tuple[bool, str | None]:
            result = super()._verify_and_upgrade(password, hashed, active)
            if hashed.startswith("$2b$"):
                verified.set()
                assert release.wait(5)
            return result

    service = PausedAuth(race_sessions, secret_key="x" * 32)
    login = asyncio.create_task(service.authenticate("race@example.com", PASSWORD))
    try:
        assert await asyncio.to_thread(verified.wait, 5)
        replacement = await asyncio.to_thread(service.hash_password, "Different456")
        async with session_scope(race_sessions) as session:
            await session.execute(update(User).values(hashed_password=replacement))
    finally:
        release.set()
    with pytest.raises(AppError) as error:
        await login
    assert error.value.status_code == 401
    async with race_sessions() as session:
        assert await session.scalar(select(User.hashed_password)) == replacement
