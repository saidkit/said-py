"""HTTP error, authentication and timestamp wire contracts."""

from datetime import datetime

import jwt
import pytest
from httpx import ASGITransport, AsyncClient

from app.config import Settings
from app.lib.database import SessionFactory
from app.main import create_app


@pytest.mark.parametrize("expired", [False, True])
async def test_bearer_failure_has_challenge(
    client: AsyncClient, settings: Settings, expired: bool
) -> None:
    headers = {}
    if expired:
        token = jwt.encode(
            {"sub": "missing", "type": "access", "iat": 1, "exp": 2},
            settings.secret_key,
            algorithm=settings.algorithm,
        )
        headers["Authorization"] = f"Bearer {token}"
    response = await client.get("/api/v1/auth/me", headers=headers)
    assert response.status_code == 401
    assert response.headers.get("www-authenticate") == "Bearer"
    assert "code" in response.json()


async def test_sqlite_registration_timestamp_is_utc(
    client: AsyncClient, user_payload: dict[str, str]
) -> None:
    response = await client.post("/api/v1/auth/register", json=user_payload)
    assert response.status_code == 201
    timestamp = datetime.fromisoformat(response.json()["created_at"])
    assert timestamp.utcoffset() is not None
    assert timestamp.utcoffset().total_seconds() == 0


async def test_unhandled_error_has_cors(
    settings: Settings, session_factory: SessionFactory
) -> None:
    app = create_app(settings=settings, session_factory=session_factory)

    @app.get("/broken")
    async def broken() -> None:
        raise RuntimeError("database unavailable")

    transport = ASGITransport(app=app, raise_app_exceptions=False)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/broken", headers={"Origin": settings.cors_origins[0]})
        assert response.status_code == 500
        assert response.json() == {"error": "Internal server error", "code": "INTERNAL_ERROR"}
        assert response.headers.get("access-control-allow-origin") == settings.cors_origins[0]
        denied = await client.get("/broken", headers={"Origin": "https://untrusted.example"})
        assert "access-control-allow-origin" not in denied.headers
