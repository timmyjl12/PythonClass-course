"""Grader for 102.12 · Async programming.

Timing margins are deliberately wide (>= 0.2 s): Windows timers tick every ~15.6 ms, so tiny delays can tie.
"""

import asyncio

import pytest


def test_fetch_all(ex):
    async def _run():
        async def fetch(item_id: int) -> str:
            await asyncio.sleep(0.01)
            return f"item-{item_id}"

        return await ex.fetch_all(fetch, [3, 1, 2])

    got = asyncio.run(_run())
    assert got == ["item-3", "item-1", "item-2"], "preserve the input order"


def test_fetch_all__empty(ex):
    async def _run():
        async def fetch(item_id: int) -> int:
            return item_id

        return await ex.fetch_all(fetch, [])

    assert asyncio.run(_run()) == []


def test_limited_gather(ex):
    async def _run():
        active = 0
        peak = 0

        async def work(n: int) -> int:
            nonlocal active, peak
            active += 1
            peak = max(peak, active)
            await asyncio.sleep(0.015)
            active -= 1
            return n * 10

        results = await ex.limited_gather([work(i) for i in range(6)], limit=2)
        return results, peak

    results, peak = asyncio.run(_run())
    assert results == [0, 10, 20, 30, 40, 50], "preserve coroutine order"
    assert peak <= 2, f"expected at most 2 concurrent tasks, saw {peak}"


def test_limited_gather__empty(ex):
    assert asyncio.run(ex.limited_gather([], limit=3)) == []


def test_first_completed(ex):
    async def _run():
        async def delayed(val: str, delay: float) -> str:
            await asyncio.sleep(delay)
            return val

        return await ex.first_completed(
            [
                delayed("slow", 0.6),
                delayed("fast", 0.0),
                delayed("medium", 0.3),
            ]
        )

    assert asyncio.run(_run()) == "fast", "return the earliest completed result"


def test_first_completed__empty_raises(ex):
    with pytest.raises(ValueError):
        asyncio.run(ex.first_completed([]))


def test_with_timeout__returns_value(ex):
    async def _run():
        async def quick() -> str:
            await asyncio.sleep(0)
            return "ok"

        return await ex.with_timeout(quick(), seconds=2.0, default="late")

    assert asyncio.run(_run()) == "ok"


def test_with_timeout__returns_default(ex):
    async def _run():
        async def slow() -> str:
            await asyncio.sleep(5)  # cancelled long before this finishes
            return "ok"

        return await ex.with_timeout(slow(), seconds=0.2, default="late")

    assert asyncio.run(_run()) == "late", "return default when the coroutine times out"
