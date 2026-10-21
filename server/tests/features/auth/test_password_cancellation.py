"""Cancellation must not release password capacity while a thread still runs."""

import asyncio
import threading

import pytest
from anyio import CapacityLimiter

from app.features.auth.service import AuthService
from app.lib.database import SessionFactory
from app.lib.errors import AppError


async def _wait_until(predicate: "callable[[], bool]", timeout: float = 5.0) -> None:
    async with asyncio.timeout(timeout):
        while not predicate():
            await asyncio.sleep(0.001)


async def test_running_and_queued_cancellation(session_factory: SessionFactory) -> None:
    entered = threading.Event()
    release = threading.Event()
    calls = 0
    active = 0
    peak = 0
    lock = threading.Lock()

    class BlockingAuth(AuthService):
        @staticmethod
        def verify_password(password: str, hashed: str) -> bool:
            nonlocal calls, active, peak
            with lock:
                calls += 1
                active += 1
                peak = max(peak, active)
            entered.set()
            assert release.wait(5)
            with lock:
                active -= 1
            return False

    limiter = CapacityLimiter(1)
    service = BlockingAuth(session_factory, secret_key="x" * 32, password_limiter=limiter)
    first = asyncio.create_task(service.authenticate("one@example.com", "password"))
    assert await asyncio.to_thread(entered.wait, 5)
    first.cancel()
    queued = asyncio.create_task(service.authenticate("two@example.com", "password"))
    await _wait_until(lambda: limiter.statistics().tasks_waiting == 1)
    queued.cancel()
    await asyncio.wait([queued])
    try:
        assert queued.cancelled()
        assert limiter.statistics().tasks_waiting == 0
        assert limiter.statistics().borrowed_tokens == 1  # the running worker keeps its token
        assert calls == 1
        assert peak == 1
    finally:
        release.set()
        results = await asyncio.gather(first, queued, return_exceptions=True)
    assert all(isinstance(value, asyncio.CancelledError) for value in results)
    assert limiter.statistics().borrowed_tokens == 0
    with pytest.raises(AppError):
        await service.authenticate("three@example.com", "password")
    assert calls == 2
