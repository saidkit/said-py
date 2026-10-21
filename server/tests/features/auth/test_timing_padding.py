"""Every credential check performs the same bcrypt and Argon2 work, whatever the account state."""

import bcrypt
import pytest
from sqlalchemy import update

from app.features.auth import service as service_module
from app.features.auth.models import User
from app.features.auth.schema import UserCreate
from app.features.auth.service import AuthService
from app.lib.database import SessionFactory, session_scope
from app.lib.errors import AppError

LEGACY_HASH = bcrypt.hashpw(b"Password123", bcrypt.gensalt(rounds=4)).decode()


async def _register(service: AuthService, email: str) -> None:
    await service.register(UserCreate(email=email, password="Password123"))


async def _make_legacy(session_factory: SessionFactory, email: str) -> None:
    async with session_scope(session_factory) as session:
        await session.execute(
            update(User).where(User.email == email).values(hashed_password=LEGACY_HASH)
        )


@pytest.mark.parametrize(
    ("account", "password"),
    [
        ("legacy", "wrong-password"),
        ("legacy", "Password123"),
        ("argon", "wrong-password"),
        ("argon", "Password123"),
        ("unknown", "wrong-password"),
    ],
)
async def test_every_path_does_one_bcrypt_and_one_argon_verification(
    session_factory: SessionFactory,
    monkeypatch: pytest.MonkeyPatch,
    account: str,
    password: str,
) -> None:
    service = AuthService(session_factory, secret_key="x" * 32)
    email = f"{account}@example.com"
    if account != "unknown":
        await _register(service, email)
    if account == "legacy":
        await _make_legacy(session_factory, email)

    counts = {"bcrypt": 0, "argon": 0}
    real_bcrypt, real_argon = service_module._bcrypt_check, service_module._argon_check

    def counting_bcrypt(candidate: str, hashed: str) -> bool:
        counts["bcrypt"] += 1
        return real_bcrypt(candidate, hashed)

    def counting_argon(candidate: str, hashed: str) -> bool:
        counts["argon"] += 1
        return real_argon(candidate, hashed)

    monkeypatch.setattr(service_module, "_bcrypt_check", counting_bcrypt)
    monkeypatch.setattr(service_module, "_argon_check", counting_argon)

    if password == "Password123":
        await service.authenticate(email, password)
    else:
        with pytest.raises(AppError):
            await service.authenticate(email, password)
    assert counts == {"bcrypt": 1, "argon": 1}


async def test_padding_can_be_disabled_once_no_legacy_hashes_remain(
    session_factory: SessionFactory, monkeypatch: pytest.MonkeyPatch
) -> None:
    service = AuthService(session_factory, secret_key="x" * 32, equalize_legacy_timing=False)
    await _register(service, "argon@example.com")
    counts = {"bcrypt": 0}

    def counting_bcrypt(candidate: str, hashed: str) -> bool:
        counts["bcrypt"] += 1
        return False

    monkeypatch.setattr(service_module, "_bcrypt_check", counting_bcrypt)
    await service.authenticate("argon@example.com", "Password123")
    with pytest.raises(AppError):
        await service.authenticate("unknown@example.com", "Password123")
    assert counts["bcrypt"] == 0
