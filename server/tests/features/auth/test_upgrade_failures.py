"""Upgrade failures never yield an authenticated user or partial hash replacement."""

import asyncio

import bcrypt
import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.features.auth.models import User
from app.features.auth.service import DUMMY_PASSWORD_HASH, AuthService
from app.lib.database import SessionFactory, session_scope


@pytest.mark.parametrize("cancel", [False, True])
async def test_upgrade_commit_failure(session_factory: SessionFactory, cancel: bool) -> None:
    original = bcrypt.hashpw(b"Password123", bcrypt.gensalt(rounds=4)).decode()
    async with session_scope(session_factory) as session:
        session.add(User(id="failure", email="failure@example.com", hashed_password=original))

    class FailingCommit(AsyncSession):
        async def commit(self) -> None:
            if cancel:
                raise asyncio.CancelledError
            raise RuntimeError("commit refused")

    failing = async_sessionmaker(
        session_factory.kw["bind"], class_=FailingCommit, expire_on_commit=False
    )
    service = AuthService(failing, secret_key="x" * 32)
    with pytest.raises(asyncio.CancelledError if cancel else RuntimeError):
        await service.authenticate("failure@example.com", "Password123")
    async with session_factory() as session:
        assert await session.scalar(select(User.hashed_password)) == original


def test_stored_argon_hash_cannot_expand_memory_budget() -> None:
    excessive = DUMMY_PASSWORD_HASH.replace("m=19456", "m=1048576")
    assert not AuthService.verify_password("anything", excessive)
