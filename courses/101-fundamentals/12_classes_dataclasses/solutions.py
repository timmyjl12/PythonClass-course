"""101.12 · Classes & dataclasses — reference solutions."""

from dataclasses import dataclass, field
from typing import Any, Self, override


@dataclass(slots=True)
class Product:
    product_id: str
    name: str
    price: float

    def __post_init__(self) -> None:
        if not self.price > 0:
            raise ValueError(f"price must be positive, got {self.price}")


@dataclass(slots=True)
class LineItem:
    product: Product
    quantity: int

    def __post_init__(self) -> None:
        if self.quantity <= 0:
            raise ValueError(f"quantity must be positive, got {self.quantity}")

    @property
    def total(self) -> float:
        return round(self.product.price * self.quantity, 2)


@dataclass
class Order:
    order_id: str
    items: list[LineItem] = field(default_factory=list)

    def add(self, item: LineItem) -> None:
        self.items.append(item)

    @property
    def total(self) -> float:
        return round(sum((item.total for item in self.items), 0.0), 2)

    @classmethod
    def from_rows(cls, order_row: dict[str, Any], item_rows: list[dict[str, Any]]) -> Self:
        order = cls(order_id=str(order_row["order_id"]))
        for row in item_rows:
            pid = str(row["product_id"])
            name = str(row.get("name", pid))
            product = Product(product_id=pid, name=name, price=float(row["unit_price"]))
            order.add(LineItem(product=product, quantity=int(row["quantity"])))
        return order


@dataclass
class DiscountedOrder(Order):
    discount_pct: float = 0.0

    def __post_init__(self) -> None:
        if not (0.0 <= self.discount_pct <= 1.0):
            raise ValueError(f"discount_pct must be between 0 and 1, got {self.discount_pct}")

    @property
    @override
    def total(self) -> float:
        return round(super().total * (1 - self.discount_pct), 2)
