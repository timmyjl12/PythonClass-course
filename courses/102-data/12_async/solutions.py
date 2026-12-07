"""102.12 · Async programming — reference solutions."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable, Sequence
from typing import Any


async def fetch_all[T](fetch: Callable[[Any], Awaitable[T]], ids: Sequence[Any]) -> list[T]:
    """Call async ``fetch(item_id)`` for every id concurrently and return results in input order."""
    if not ids:
        return []
    return list(await asyncio.gather(*(fetch(item_id) for item_id in ids)))


async def limited_gather[T](coros: Sequence[Awaitable[T]], limit: int) -> list[T]:
    """Run ``coros`` concurrently with at most ``limit`` running at once, preserving order."""
    if limit < 1:
        raise ValueError("limit must be at least 1")
    if not coros:
        return []
    sem = asyncio.Semaphore(limit)

    async def _bounded(coro: Awaitable[T]) -> T:
        async with sem:
            return await coro

    return list(await asyncio.gather(*(_bounded(c) for c in coros)))


async def first_completed[T](coros: Sequence[Awaitable[T]]) -> T:
    """Run ``coros`` concurrently, return the first result to finish, and cancel the rest."""
    if not coros:
        raise ValueError("coros must not be empty")
    tasks = [asyncio.create_task(c) for c in coros]
    done, pending = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
    for task in pending:
        task.cancel()
    if pending:
        await asyncio.gather(*pending, return_exceptions=True)
    winner = next(iter(done))
    return winner.result()


async def with_timeout[T](coro: Awaitable[T], seconds: float, default: T) -> T:
    """Await ``coro`` with a ``seconds`` limit; return ``default`` if it times out."""
    try:
        async with asyncio.timeout(seconds):
            return await coro
    except TimeoutError:
        return default
