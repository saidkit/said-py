"""Auth service: tokens and passwords, called directly with an injected session factory."""

from datetime import UTC, datetime

import jwt
import pytest

from app.features.auth.schema import UserCreate
from app.features.auth.service import AuthService
from app.lib.database import SessionFactory
from app.lib.errors import AppError


@pytest.fixture
def service(session_factory: SessionFactory) -> AuthService:
    return AuthService(
        session_factory,
        secret_key="unit-secret-" + "0" * 21,
        access_token_expire_minutes=1,
        refresh_token_expire_days=1,
    )


def test_password_hash_roundtrip(service: AuthService) -> None:
    hashed = service.hash_password("Password123")
    assert hashed != "Password123"
    assert service.verify_password("Password123", hashed)
    assert not service.verify_password("Password124", hashed)


async def test_tokens_carry_exp_type_and_subject(service: AuthService) -> None:
    user = await service.register(UserCreate(email="a@example.com", password="Password123"))
    access = service.decode_token(service.create_access_token(user))
    refresh = service.decode_token(service.create_refresh_token(user))
    assert access["sub"] == user.id and access["type"] == "access"
    assert refresh["sub"] == user.id and refresh["type"] == "refresh"
    assert datetime.fromtimestamp(access["exp"], UTC) > datetime.now(UTC)
    assert refresh["exp"] > access["exp"]


def test_decode_rejects_other_secret(service: AuthService) -> None:
    forged = jwt.encode(
        {"sub": "x", "type": "access"}, "other-secret-" + "0" * 20, algorithm="HS256"
    )
    with pytest.raises(AppError) as excinfo:
        service.decode_token(forged)
    assert excinfo.value.status_code == 401


async def test_authenticate_inactive_user_is_forbidden(
    service: AuthService, session_factory: SessionFactory
) -> None:
    user = await service.register(UserCreate(email="b@example.com", password="Password123"))
    async with session_factory() as session:
        stored = await session.get(type(user), user.id)
        assert stored is not None
        stored.is_active = False
        await session.commit()
    with pytest.raises(AppError) as excinfo:
        await service.authenticate("b@example.com", "Password123")
    assert excinfo.value.status_code == 403
    assert excinfo.value.code == "USER_INACTIVE"
