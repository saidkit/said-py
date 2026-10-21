"""Password upgrades preserve credentials and fail closed."""

import bcrypt
import pytest
from sqlalchemy import select, update

from app.features.auth.models import User
from app.features.auth.schema import UserCreate
from app.features.auth.service import AuthService
from app.lib.database import SessionFactory, session_scope
from app.lib.errors import AppError

PASSWORD = "Password123"


async def seed_legacy(factory: SessionFactory, *, active: bool = True) -> str:
    hashed = bcrypt.hashpw(PASSWORD.encode(), bcrypt.gensalt(rounds=4)).decode()
    async with session_scope(factory) as session:
        session.add(
            User(id="legacy", email="legacy@example.com", hashed_password=hashed, is_active=active)
        )
    return hashed


async def stored_hash(factory: SessionFactory) -> str:
    async with factory() as session:
        value = await session.scalar(select(User.hashed_password).where(User.id == "legacy"))
    assert value is not None
    return value


async def test_registration_and_upgrade(session_factory: SessionFactory) -> None:
    service = AuthService(session_factory, secret_key="x" * 32)
    created = await service.register(UserCreate(email="new@example.com", password=PASSWORD))
    assert created.hashed_password.startswith("$argon2id$")
    await seed_legacy(session_factory)
    await service.authenticate("legacy@example.com", PASSWORD)
    upgraded = await stored_hash(session_factory)
    assert upgraded.startswith("$argon2id$")
    assert len(upgraded) <= 128
    await service.authenticate("legacy@example.com", PASSWORD)
    assert await stored_hash(session_factory) == upgraded


@pytest.mark.parametrize(("active", "password"), [(True, "wrong"), (False, PASSWORD)])
async def test_rejected_login_never_upgrades(
    session_factory: SessionFactory, active: bool, password: str
) -> None:
    original = await seed_legacy(session_factory, active=active)
    service = AuthService(session_factory, secret_key="x" * 32)
    with pytest.raises(AppError):
        await service.authenticate("legacy@example.com", password)
    assert await stored_hash(session_factory) == original


@pytest.mark.parametrize(
    "hashed", ["not-a-hash", "$argon2id$broken", "$2b$broken", "$scrypt$unsupported"]
)
async def test_malformed_hash_is_redacted_failure(
    session_factory: SessionFactory, hashed: str
) -> None:
    await seed_legacy(session_factory)
    async with session_scope(session_factory) as session:
        await session.execute(update(User).values(hashed_password=hashed))
    with pytest.raises(AppError) as caught:
        await AuthService(session_factory, secret_key="x" * 32).authenticate(
            "legacy@example.com", PASSWORD
        )
    assert caught.value.status_code == 401
    assert hashed not in str(caught.value)
    assert await stored_hash(session_factory) == hashed


async def test_registration_hashes_before_opening_a_session(
    session_factory: SessionFactory,
) -> None:
    from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

    open_sessions = 0

    class TrackingSession(AsyncSession):
        async def __aenter__(self) -> "TrackingSession":
            nonlocal open_sessions
            open_sessions += 1
            return self

        async def __aexit__(self, *exc: object) -> None:
            nonlocal open_sessions
            open_sessions -= 1
            await super().__aexit__(*exc)

    seen: list[int] = []

    class ObservingAuth(AuthService):
        @staticmethod
        def hash_password(password: str) -> str:
            seen.append(open_sessions)
            return AuthService.hash_password(password)

    tracking = async_sessionmaker(class_=TrackingSession, **session_factory.kw)
    service = ObservingAuth(tracking, secret_key="x" * 32)
    await service.register(UserCreate(email="early@example.com", password="Password123"))
    assert seen == [0]
