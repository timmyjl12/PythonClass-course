"""101.13 · Type hints — reference solutions."""

from collections.abc import Callable, Iterable
from typing import Protocol, TypedDict, get_type_hints


class OrderRow(TypedDict):
    order_id: str
    item_count: int


class Shape(Protocol):
    def area(self) -> float: ...


def first[T](xs: list[T]) -> T | None:
    return xs[0] if xs else None


def to_order_row(d: dict[str, object]) -> OrderRow:
    order_id = d.get("order_id")
    item_count = d.get("item_count")
    if not isinstance(order_id, str):
        raise ValueError("order_id must be a string")
    if type(item_count) is not int:  # bool is an int subclass, but not an item count.
        raise ValueError("item_count must be an int")
    return {"order_id": order_id, "item_count": item_count}


def hint_names(func: Callable[..., object]) -> dict[str, str]:
    return {
        name: hint.__name__ if isinstance(hint, type) else str(hint)
        for name, hint in get_type_hints(func).items()
    }


def total_area(shapes: Iterable[Shape]) -> float:
    return sum((shape.area() for shape in shapes), 0.0)
