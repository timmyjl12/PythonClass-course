"""101.02 · Variables, numbers & math — exercises.

Work in workspace/101.02/exercises.py (created by `uv run course start 101.02`).
Replace each `raise NotImplementedError` with your code, then run `uv run course check 101.02`.
"""


def line_total(qty: int, unit_price: float, discount_pct: float = 0.0) -> float:
    """Return the line total after a percentage discount, rounded to 2 decimal places.

    ``discount_pct`` is a fraction from 0.0 to 1.0 (Harbor Goods convention: ``0.10`` means 10% off).

    >>> line_total(3, 12.50, 0.10)
    33.75
    >>> line_total(2, 19.99, 0.0)
    39.98
    """
    raise NotImplementedError


def split_bill(total: float, people: int) -> list[float]:
    """Split ``total`` across ``people`` so the shares sum to ``total`` exactly.

    Work in whole cents. Any leftover cents go one each to the first people.
    Raise ``ValueError`` if ``people <= 0``.

    >>> split_bill(10.00, 3)
    [3.34, 3.33, 3.33]
    >>> split_bill(10.00, 4)
    [2.5, 2.5, 2.5, 2.5]
    """
    raise NotImplementedError


def celsius_to_fahrenheit(c: float) -> float:
    """Convert a temperature in Celsius to Fahrenheit: ``c * 9 / 5 + 32``.

    >>> celsius_to_fahrenheit(0)
    32.0
    >>> celsius_to_fahrenheit(100)
    212.0
    """
    raise NotImplementedError


def format_money(x: float) -> str:
    """Format a number as US dollars with commas and 2 decimal places.

    Negative amounts should place the minus sign before the dollar sign.

    >>> format_money(1234.5)
    '$1,234.50'
    >>> format_money(-42.1)
    '-$42.10'
    """
    raise NotImplementedError


def average_order_value(totals: list[float]) -> float:
    """Return the mean of ``totals``, rounded to 2 decimal places.

    Return ``0.0`` if ``totals`` is empty.

    >>> average_order_value([20.0, 30.0, 40.0])
    30.0
    >>> average_order_value([])
    0.0
    """
    raise NotImplementedError
