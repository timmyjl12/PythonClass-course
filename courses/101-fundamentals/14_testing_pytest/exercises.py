"""101.14 · Testing with pytest — exercises.

Work in workspace/101.14/exercises.py (created by `uv run course start 101.14`).
Replace each `raise NotImplementedError` with your code, then run `uv run course check 101.14`.
"""


def is_valid_sku(s: str) -> bool:
    """Return whether ``s`` matches the Harbor SKU format ``HG-AAA-12345``.

    Require the exact prefix ``HG-``, three uppercase ASCII letters, a dash, and five
    ASCII digits. Do not trim whitespace or change case.

    >>> is_valid_sku("HG-KIT-00001")
    True
    >>> is_valid_sku("HG-kit-00001")
    False
    """
    raise NotImplementedError


def apply_promo(total: float, code: str, promos: dict[str, float]) -> float:
    """Apply the named discount fraction and return the total rounded to cents.

    Code lookup is case-sensitive. For an unknown code, use a zero discount. Assume
    fractions in ``promos`` are between zero and one, inclusive. Do not change ``promos``.

    >>> apply_promo(40.0, "SAVE10", {"SAVE10": 0.10})
    36.0
    """
    raise NotImplementedError


def test_cases_for_is_even() -> list[tuple[int, bool]]:
    """Return ``(number, expected_is_even)`` cases, with correct boolean answers.

    Include at least one negative, zero, and at least one odd number.

    >>> (0, True) in test_cases_for_is_even()
    True
    """
    raise NotImplementedError


def count_failures(pytest_summary_line: str) -> int:
    """Return the count before ``failed`` in a plain-text pytest summary line.

    Return ``0`` if no ``failed`` count appears. Do not count ``xfailed`` (expected failures)
    or ``error`` as ``failed``.

    >>> count_failures("3 passed, 2 failed in 0.1s")
    2
    """
    raise NotImplementedError
