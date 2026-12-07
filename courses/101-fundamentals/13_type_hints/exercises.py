"""101.13 · Type hints — exercises.

Work in workspace/101.13/exercises.py (created by `uv run course start 101.13`).
Replace each `raise NotImplementedError` with your code, then run `uv run course check 101.13`.
"""

from collections.abc import Callable, Iterable
from typing import Protocol, TypedDict


class OrderRow(TypedDict):
    order_id: str
    item_count: int


class Shape(Protocol):
    def area(self) -> float: ...


def first[T](xs: list[T]) -> T | None:
    """Return the first element of ``xs``, or ``None`` if the list is empty.

    >>> first(["S001", "S002"])
    'S001'
    >>> first([]) is None
    True
    """
    raise NotImplementedError


def to_order_row(d: dict[str, object]) -> OrderRow:
    """Return a new dict with just ``order_id`` (str) and ``item_count`` (int, not bool).

    Ignore extra keys. Raise ``ValueError`` if either required key is missing or has the wrong type.

    >>> to_order_row({"order_id": "O001", "item_count": 2, "store_id": "S001"})
    {'order_id': 'O001', 'item_count': 2}
    """
    raise NotImplementedError


def hint_names(func: Callable[..., object]) -> dict[str, str]:
    """Return resolved parameter and return annotations as readable names.

    Use ``typing.get_type_hints``. For classes use ``__name__``; for other hints use ``str(hint)``.
    Unannotated parameters are absent.

    >>> def has_stock(count: "int") -> bool:
    ...     return count > 0
    >>> hint_names(has_stock)
    {'count': 'int', 'return': 'bool'}
    """
    raise NotImplementedError


def total_area(shapes: Iterable[Shape]) -> float:
    """Add the areas of all shapes. Return ``0.0`` for no shapes.

    The objects do not need to inherit from ``Shape``; they just need an ``area()`` method.

    >>> class Panel:
    ...     def area(self) -> float:
    ...         return 2.5
    >>> total_area([Panel(), Panel()])
    5.0
    """
    raise NotImplementedError
