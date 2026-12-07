"""101.07 · Loops & comprehensions — reference solutions."""

from typing import Any


def running_totals(xs: list[float]) -> list[float]:
    out: list[float] = []
    acc = 0.0
    for x in xs:
        acc += x
        out.append(round(acc, 2))
    return out


def first_order_over(totals: list[float], threshold: float) -> int | None:
    for idx, total in enumerate(totals):
        if total > threshold:
            return idx
    return None


def pair_up(ids: list[str], names: list[str]) -> dict[str, str]:
    return dict(zip(ids, names, strict=False))


def squares_of_evens(n: int) -> list[int]:
    return [x * x for x in range(1, n + 1) if x % 2 == 0]


def fizzbuzz_sku(n: int) -> list[str]:
    out: list[str] = []
    for i in range(1, n + 1):
        if i % 15 == 0:
            out.append("HG-PROMO")
        elif i % 3 == 0:
            out.append("HG-BULK")
        elif i % 5 == 0:
            out.append("HG-VIP")
        else:
            out.append(f"HG-{i:03d}")
    return out


def chunk(items: list[Any], size: int) -> list[list[Any]]:
    if size <= 0:
        raise ValueError("chunk size must be positive")
    return [items[i : i + size] for i in range(0, len(items), size)]
