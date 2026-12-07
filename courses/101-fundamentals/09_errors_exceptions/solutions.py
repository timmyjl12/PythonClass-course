"""101.09 · Errors & exceptions — reference solutions."""

from typing import Any


class InvalidQuantityError(ValueError):
    """Raised when an order quantity is not a positive integer."""


def parse_money(text: str) -> float:
    if not isinstance(text, str):
        raise ValueError(f"Expected a string, got {type(text).__name__}")
    cleaned = text.strip().removeprefix("$").replace(",", "").strip()
    if not cleaned:
        raise ValueError("Money string is empty")
    try:
        return float(cleaned)
    except ValueError as err:
        raise ValueError(f"Cannot parse money value: {text!r}") from err


def safe_divide(a: float, b: float, default: float = 0.0) -> float:
    try:
        return a / b
    except ZeroDivisionError:
        return default


def check_quantity(q: int) -> int:
    if isinstance(q, bool) or not isinstance(q, int) or q <= 0:
        raise InvalidQuantityError(f"Quantity must be a positive integer, got {q!r}")
    return q


def parse_rows(rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[str]]:
    good: list[dict[str, Any]] = []
    errors: list[str] = []
    for idx, row in enumerate(rows):
        try:
            total = parse_money(str(row["order_total"]))
            qty = check_quantity(row["quantity"])
        except (KeyError, ValueError) as err:
            errors.append(f"Row {idx}: {err}")
        else:
            good.append({"order_total": total, "quantity": qty})
    return good, errors
