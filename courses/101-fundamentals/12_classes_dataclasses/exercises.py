"""101.12 · Classes & dataclasses — exercises.

Work in workspace/101.12/exercises.py (created by `uv run course start 101.12`).
Replace each `raise NotImplementedError` with your code, then run `uv run course check 101.12`.
"""

from dataclasses import dataclass, field
from typing import Any, Self, override


@dataclass(slots=True)
class Product:
    """A Harbor Goods product with positive ``price``.

    Validate in ``__post_init__`` that ``price > 0``; otherwise raise ``ValueError``.

    >>> Product("P001", "Harbor Mug", 14.99).price
    14.99
    """

    product_id: str
    name: str
    price: float

    def __post_init__(self) -> None:
        raise NotImplementedError


@dataclass(slots=True)
class LineItem:
    """One line on an order: a ``product`` and a positive ``quantity``.

    Validate in ``__post_init__`` that ``quantity > 0``; otherwise raise ``ValueError``.
    Expose a ``total`` property returning ``round(self.product.price * self.quantity, 2)``.

    >>> LineItem(Product("P001", "Mug", 12.50), 2).total
    25.0
    """

    product: Product
    quantity: int

    def __post_init__(self) -> None:
        raise NotImplementedError

    @property
    def total(self) -> float:
        """Return line total rounded to 2 decimal places."""
        raise NotImplementedError


@dataclass
class Order:
    """A customer order composed of ``LineItem`` objects.

    - ``add(item)`` appends a ``LineItem`` to ``self.items``.
    - ``total`` property returns ``round(sum(item.total for item in self.items), 2)``.
    - ``from_rows(order_row, item_rows)`` builds an order from dictionaries.

    >>> o = Order("O1")
    >>> o.add(LineItem(Product("P1", "Mug", 10.0), 2))
    >>> o.total
    20.0
    """

    order_id: str
    items: list[LineItem] = field(default_factory=list)

    def add(self, item: LineItem) -> None:
        raise NotImplementedError

    @property
    def total(self) -> float:
        raise NotImplementedError

    @classmethod
    def from_rows(cls, order_row: dict[str, Any], item_rows: list[dict[str, Any]]) -> Self:
        """Build an order using ``cls`` and the string form of ``order_row['order_id']``.

        Each item row already belongs to this order. It has ``product_id``, ``unit_price``,
        and ``quantity``. Create a product using its unit price as a float. Use ``name``
        if present, otherwise the product ID. Convert quantity to an int for the line item.
        The total is before discounts, tax, or shipping.

        >>> order = Order.from_rows({"order_id": "O1"}, [
        ...     {"product_id": "P1", "unit_price": "12.50", "quantity": "2"}
        ... ])
        >>> order.total
        25.0
        """
        raise NotImplementedError


@dataclass
class DiscountedOrder(Order):
    """An ``Order`` with a percentage discount (e.g. ``0.10`` for 10% off).

    Validate ``0.0 <= discount_pct <= 1.0`` in ``__post_init__`` (else raise ``ValueError``).
    Override ``total`` to return ``round(super().total * (1 - self.discount_pct), 2)``.

    >>> d = DiscountedOrder("O2", discount_pct=0.10)
    >>> d.add(LineItem(Product("P1", "Kettle", 50.0), 1))
    >>> d.total
    45.0
    """

    discount_pct: float = 0.0

    def __post_init__(self) -> None:
        raise NotImplementedError

    @property
    @override
    def total(self) -> float:
        raise NotImplementedError
