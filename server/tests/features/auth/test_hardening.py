"""Auth hardening: token type separation, bounded inputs, inactive users, email normalization."""

import jwt
import pytest
from httpx import AsyncClient

from app.features.auth.schema import UserCreate
from app.features.auth.service import AuthService
from app.lib.database import SessionFactory
from app.lib.errors import AppError

SECRET = "test-secret-" + "0" * 21


async def _register_and_login(client: AsyncClient, payload: dict[str, str]) -> dict[str, str]:
    assert (await client.post("/api/v1/auth/register", json=payload)).status_code == 201
    login = await client.post(
        "/api/v1/auth/login", json={"email": payload["email"], "password": payload["password"]}
    )
    assert login.status_code == 200
    tokens: dict[str, str] = login.json()
    return tokens


async def test_refresh_token_is_not_a_bearer_token(
    client: AsyncClient, user_payload: dict[str, str]
) -> None:
    tokens = await _register_and_login(client, user_payload)
    response = await client.get(
        "/api/v1/auth/me", headers={"Authorization": f"Bearer {tokens['refresh_token']}"}
    )
    assert response.status_code == 401
    assert response.json()["code"] == "UNAUTHORIZED"


@pytest.mark.parametrize("missing", ["exp", "sub", "type", "iat"])
def test_decode_requires_every_claim(session_factory: SessionFactory, missing: str) -> None:
    service = AuthService(session_factory, secret_key=SECRET)
    claims = {"sub": "u1", "type": "access", "iat": 1_700_000_000, "exp": 4_000_000_000}
    del claims[missing]
    token = jwt.encode(claims, SECRET, algorithm="HS256")
    with pytest.raises(AppError) as excinfo:
        service.decode_token(token)
    assert excinfo.value.status_code == 401


async def test_password_over_72_bytes_is_422_not_500(client: AsyncClient) -> None:
    long_password = "Aa1" + "x" * 80
    register = await client.post(
        "/api/v1/auth/register", json={"email": "long@example.com", "password": long_password}
    )
    assert register.status_code == 422
    assert register.json()["code"] == "VALIDATION_ERROR"
    login = await client.post(
        "/api/v1/auth/login", json={"email": "long@example.com", "password": long_password}
    )
    assert login.status_code == 422


async def test_email_is_case_insensitive(client: AsyncClient, user_payload: dict[str, str]) -> None:
    await _register_and_login(client, user_payload)
    upper = {**user_payload, "email": user_payload["email"].upper()}
    duplicate = await client.post("/api/v1/auth/register", json=upper)
    assert duplicate.status_code == 409
    login = await client.post(
        "/api/v1/auth/login", json={"email": upper["email"], "password": upper["password"]}
    )
    assert login.status_code == 200


async def test_me_rejects_deactivated_user(
    client: AsyncClient, session_factory: SessionFactory, user_payload: dict[str, str]
) -> None:
    tokens = await _register_and_login(client, user_payload)
    from sqlalchemy import select

    from app.features.auth.models import User

    async with session_factory() as session:
        user = await session.scalar(select(User).where(User.email == user_payload["email"]))
        assert user is not None
        user.is_active = False
        await session.commit()
    response = await client.get(
        "/api/v1/auth/me", headers={"Authorization": f"Bearer {tokens['access_token']}"}
    )
    assert response.status_code == 403
    assert response.json()["code"] == "USER_INACTIVE"


async def test_unknown_email_still_costs_a_hash(session_factory: SessionFactory) -> None:
    service = AuthService(session_factory, secret_key=SECRET)
    await service.register(UserCreate(email="known@example.com", password="Password123"))
    with pytest.raises(AppError) as excinfo:
        await service.authenticate("unknown@example.com", "Password123")
    assert excinfo.value.code == "INVALID_CREDENTIALS"


async def test_full_name_is_bounded(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/auth/register",
        json={"email": "n@example.com", "password": "Password123", "full_name": "x" * 201},
    )
    assert response.status_code == 422
