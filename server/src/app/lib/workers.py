"""Bounded synchronous work that retains its capacity until the thread finishes."""

import asyncio
from collections.abc import Callable
from functools import partial

from anyio import CancelScope, CapacityLimiter, to_thread


async def run_bounded[**P, T](
    limiter: CapacityLimiter, function: Callable[P, T], *args: P.args, **kwargs: P.kwargs
) -> T:
    """Cancel queued work; drain running work before propagating cancellation."""
    async with limiter:
        worker = asyncio.create_task(to_thread.run_sync(partial(function, *args, **kwargs)))
        try:
            return await asyncio.shield(worker)
        except asyncio.CancelledError:
            with CancelScope(shield=True):
                while not worker.done():
                    try:
                        await asyncio.shield(worker)
                    except asyncio.CancelledError:
                        continue
                    except Exception:  # noqa: BLE001 - cancellation wins after draining the worker
                        break
                if not worker.cancelled():
                    worker.exception()
            raise
