"""Password work runs off-loop and respects the injected worker capacity."""

import asyncio
import threading

import pytest
from anyio import CapacityLimiter

from app.features.auth.schema import UserCreate
from app.features.auth.service import AuthService
from app.lib.database import SessionFactory
from app.lib.errors import AppError


async def test_password_operations_run_off_loop(session_factory: SessionFactory) -> None:
    calls: list[tuple[str, int]] = []

    class RecordingAuth(AuthService):
        @staticmethod
        def hash_password(password: str) -> str:
            calls.append(("hash", threading.get_ident()))
            return "hashed"

        @staticmethod
        def verify_password(password: str, hashed: str) -> bool:
            calls.append(("verify", threading.get_ident()))
            return True

    service = RecordingAuth(session_factory, secret_key="x" * 32)
    calls.clear()
    await service.register(UserCreate(email="worker@example.com", password="Password123"))
    await service.authenticate("worker@example.com", "Password123")
    with pytest.raises(AppError):
        await service.authenticate("unknown@example.com", "Password123")
    assert [operation for operation, _ in calls] == ["hash", "verify", "verify"]
    assert all(thread != threading.get_ident() for _, thread in calls)


async def test_password_workers_are_bounded_by_the_injected_limiter(
    session_factory: SessionFactory,
) -> None:
    """Six logins, a limiter of two: exactly two verifications run at a time.

    The barrier only opens when two verifications are inside it, so a limiter of one would
    time out (BrokenBarrierError) and a wider limiter would raise the recorded peak.
    """
    active = 0
    peak = 0
    lock = threading.Lock()
    pair = threading.Barrier(2)

    class PairedAuth(AuthService):
        @staticmethod
        def verify_password(password: str, hashed: str) -> bool:
            nonlocal active, peak
            with lock:
                active += 1
                peak = max(peak, active)
            pair.wait(5)
            with lock:
                active -= 1
            return False

    service = PairedAuth(session_factory, secret_key="x" * 32, password_limiter=CapacityLimiter(2))
    outcomes = await asyncio.gather(
        *(service.authenticate(f"missing{i}@example.com", "password") for i in range(6)),
        return_exceptions=True,
    )
    assert all(isinstance(result, AppError) for result in outcomes)
    assert peak == 2
