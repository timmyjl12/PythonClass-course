"""101.02 · Variables, numbers & math — reference solutions."""


def line_total(qty: int, unit_price: float, discount_pct: float = 0.0) -> float:
    """Return the line total after a percentage discount, rounded to 2 decimal places."""
    gross = qty * unit_price
    net = gross * (1 - discount_pct)
    return round(net, 2)


def split_bill(total: float, people: int) -> list[float]:
    """Split ``total`` across ``people`` so the shares sum exactly to ``total``."""
    if people <= 0:
        raise ValueError("people must be a positive integer")
    total_cents = round(total * 100)
    base, remainder = divmod(total_cents, people)
    # Give 1 extra cent to the first `remainder` people so the sum is exact.
    return [(base + (1 if i < remainder else 0)) / 100 for i in range(people)]


def celsius_to_fahrenheit(c: float) -> float:
    """Convert degrees Celsius to degrees Fahrenheit."""
    return c * 9 / 5 + 32


def format_money(x: float) -> str:
    """Format a number as US dollars with commas and 2 decimal places."""
    if x < 0:
        return f"-${abs(x):,.2f}"
    return f"${x:,.2f}"


def average_order_value(totals: list[float]) -> float:
    """Return the mean of ``totals``, rounded to 2 decimal places. Return 0.0 if empty."""
    if not totals:
        return 0.0
    return round(sum(totals) / len(totals), 2)
