"""Opt-in real PostgreSQL race regression; every run owns its disposable database."""

import asyncio
import subprocess

import pytest
from sqlalchemy import text

from app.lib.database import build_engine, create_schema


def docker(*args: str) -> str:
    """Run Docker with bounded waiting; never touch pre-existing containers."""
    return subprocess.check_output(["docker", *args], text=True, timeout=60).strip()


async def test_concurrent_postgres_schema_startup(request: pytest.FixtureRequest) -> None:
    if not request.config.getoption("--postgres"):
        pytest.skip("requires --postgres and Docker")
    container = docker(
        "run",
        "--rm",
        "-d",
        "-e",
        "POSTGRES_HOST_AUTH_METHOD=trust",
        "-p",
        "127.0.0.1::5432",
        "postgres:16-alpine",
    )
    engines = []
    try:
        for _ in range(100):
            ready = subprocess.run(
                ["docker", "exec", container, "pg_isready", "-h", "127.0.0.1", "-U", "postgres"],
                capture_output=True,
                timeout=10,
            )
            if ready.returncode == 0:
                break
            await asyncio.sleep(0.1)
        else:
            pytest.fail("PostgreSQL did not become ready")
        port = docker("port", container, "5432/tcp").rsplit(":", 1)[1]
        url = f"postgresql+asyncpg://postgres@127.0.0.1:{port}/postgres"
        engines = [build_engine(url) for _ in range(8)]
        async with engines[0].begin() as connection:
            await connection.execute(
                text(
                    "CREATE FUNCTION slow_table_creation() RETURNS event_trigger "
                    "LANGUAGE plpgsql AS $$ BEGIN PERFORM pg_sleep(0.2); END; $$"
                )
            )
            await connection.execute(
                text(
                    "CREATE EVENT TRIGGER widen_creation_race ON ddl_command_start "
                    "WHEN TAG IN ('CREATE TABLE') EXECUTE FUNCTION slow_table_creation()"
                )
            )
        results = await asyncio.gather(
            *(create_schema(engine) for engine in engines), return_exceptions=True
        )
        assert results == [None] * len(engines), [str(r) for r in results if r is not None]
        async with engines[0].connect() as connection:
            assert await connection.scalar(text("SELECT count(*) FROM users")) == 0
    finally:
        for engine in engines:
            await engine.dispose()
        docker("rm", "-f", container)
