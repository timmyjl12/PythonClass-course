"""101.14 · Testing with pytest — reference solutions."""

import re


def is_valid_sku(s: str) -> bool:
    return re.fullmatch(r"HG-[A-Z]{3}-[0-9]{5}", s) is not None


def apply_promo(total: float, code: str, promos: dict[str, float]) -> float:
    return round(total * (1 - promos.get(code, 0.0)), 2)


def test_cases_for_is_even() -> list[tuple[int, bool]]:
    return [(-4, True), (-3, False), (0, True), (3, False), (4, True)]


def count_failures(pytest_summary_line: str) -> int:
    match = re.search(r"\b([0-9]+) failed\b", pytest_summary_line)
    return int(match[1]) if match else 0
