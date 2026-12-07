"""102.12 · Async programming — exercises.

Work in workspace/102.12/exercises.py, then run `uv run course check 102.12`.
"""

from collections.abc import Awaitable, Callable, Iterable
from typing import Any


async def fetch_all[T](fetch: Callable[[Any], Awaitable[T]], ids: Iterable[Any]) -> list[T]:
    """Call async ``fetch(item_id)`` concurrently for every id in ``ids``.

    Returns results in the **same order** as ``ids``.

    >>> import asyncio
    >>> async def double(x):
    ...     return x * 2
    >>> asyncio.run(fetch_all(double, [1, 2, 3]))
    [2, 4, 6]
    """
    raise NotImplementedError


async def limited_gather[T](coros: Iterable[Awaitable[T]], limit: int) -> list[T]:
    """Run ``coros`` concurrently with at most ``limit`` running at once.

    Preserves input order. Raises ``ValueError`` if ``limit < 1``.

    >>> import asyncio
    >>> async def ident(x):
    ...     return x
    >>> asyncio.run(limited_gather([ident(1), ident(2)], limit=1))
    [1, 2]
    """
    raise NotImplementedError


async def first_completed[T](coros: Iterable[Awaitable[T]]) -> T:
    """Run ``coros`` concurrently and return the result of the first one to finish.

    Cancels any remaining pending tasks before returning.
    Raises ``ValueError`` if ``coros`` is empty.

    >>> import asyncio
    >>> async def slow():
    ...     await asyncio.sleep(0.05)
    ...     return "slow"
    >>> async def fast():
    ...     await asyncio.sleep(0.005)
    ...     return "fast"
    >>> asyncio.run(first_completed([slow(), fast()]))
    'fast'
    """
    raise NotImplementedError


async def with_timeout[T](coro: Awaitable[T], seconds: float, default: T) -> T:
    """Await ``coro`` with a ``seconds`` deadline; return ``default`` on timeout.

    >>> import asyncio
    >>> async def slow():
    ...     await asyncio.sleep(0.05)
    ...     return "done"
    >>> asyncio.run(with_timeout(slow(), 0.005, "timed out"))
    'timed out'
    """
    raise NotImplementedError
