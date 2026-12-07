import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo

    from pyclass import data
    from pyclass import lesson as L

    return L, data, mo


@app.cell
def _(L):
    L.header("101.12")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Classes keep data and behavior together

    A **class** describes a kind of object. Each object you create from it is an **instance**.
    `__init__` sets up a new instance. An **attribute** is a named value on it. A **method** is
    a function defined on the class. Inside a method, `self` is the instance receiving the call.
    """)
    return


@app.cell
def _():
    class Stock:
        def __init__(self, product_id: str, quantity: int):
            self.product_id = product_id
            self.quantity = quantity

        def is_low(self) -> bool:
            return self.quantity < 5

    _stock = Stock("P001", 3)
    print(_stock.product_id, "needs restocking?", _stock.is_low())
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Properties: validate on assignment

    A **property** runs a method when you read an attribute. A property **setter** runs when
    you assign to it. Both construction and later changes use the same validation below.
    Store the underlying value in `_quantity` so the setter does not call itself again.
    """)
    return


@app.cell
def _():
    class Inventory:
        def __init__(self, quantity: int):
            self.quantity = quantity

        @property
        def quantity(self) -> int:
            return self._quantity

        @quantity.setter
        def quantity(self, value: int) -> None:
            if value < 0:
                raise ValueError("stock cannot be negative")
            self._quantity = value

    _inventory = Inventory(3)
    _inventory.quantity = 7
    try:
        _inventory.quantity = -1
    except ValueError as _error:
        print(_error)
    print("Stock still on hand:", _inventory.quantity)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Special methods: display, equality, and order

    Python calls **special methods** for familiar operations. `repr(x)` uses `__repr__` for a
    useful debugging display. `==` calls `__eq__`, and `<` calls `__lt__`. For an unsupported
    comparison type, return `NotImplemented` so Python can try the other operand or use its
    normal fallback. That's a value, not the exception `NotImplementedError`.
    """)
    return


@app.cell
def _():
    class Shelf:
        def __init__(self, number: int):
            self.number = number

        def __repr__(self):
            return f"Shelf({self.number})"

        def __eq__(self, other):
            if not isinstance(other, Shelf):
                return NotImplemented
            return self.number == other.number

        def __lt__(self, other):
            if not isinstance(other, Shelf):
                return NotImplemented
            return self.number < other.number

    print(sorted([Shelf(3), Shelf(1), Shelf(2)]))
    print("Same shelf?", Shelf(1) == Shelf(1))
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Dataclasses write repetitive methods for you

    `@dataclass` generates `__init__`, `__repr__`, and `__eq__` from annotated fields.
    `slots=True` usually reduces per-instance memory and prevents adding arbitrary attributes.
    `frozen=True` prevents field reassignment, and `order=True` compares fields in declaration order.
    Here, sort by price first and by product ID to break ties. `__post_init__` runs after the
    generated `__init__` and is a good place to validate fields.
    """)
    return


@app.cell
def _(data):
    from dataclasses import dataclass, field

    @dataclass(slots=True, frozen=True, order=True)
    class Product:
        price: float
        product_id: str
        name: str = field(compare=False)

        def __post_init__(self) -> None:
            if not self.price > 0:
                raise ValueError("price must be positive")

    _rows = data.load("products", size="tiny").head(3).to_dict(orient="records")
    _products = [Product(r["list_price"], r["product_id"], r["product_name"]) for r in _rows]
    print(*sorted(_products), sep="\n")
    return Product, dataclass, field


@app.cell
def _(mo):
    mo.md(r"""
    ## Composition: an order *has* items

    A line item **has a** product. An order **has many** line items. This way of building a class
    out of smaller objects is called **composition**. An order isn't a kind of product, so don't
    make it inherit from `Product`. Calculate totals from the current items instead of storing a
    second value that can drift. `field(default_factory=list)` makes a fresh list per order.
    """)
    return


@app.cell
def _(Product, dataclass, field):
    @dataclass
    class LineItem:
        product: Product
        quantity: int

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
            return round(sum(item.total for item in self.items), 2)

    _order = Order("O001")
    _order.add(LineItem(Product(12.50, "P001", "Harbor Mug"), 2))
    print(f"{_order.order_id}: ${_order.total:.2f}")
    print("Another order starts empty:", Order("O002").items)
    return LineItem, Order


@app.cell
def _(mo):
    mo.md(r"""
    ## Class methods and static methods

    A `@classmethod` receives the class as `cls`. Use it for an **alternative constructor**,
    another way to create an object, such as `from_row`. Calling `cls(...)` works even when a
    subclass calls the method. A `@staticmethod` gets neither `self` nor `cls`; it's a helper
    that lives on the class because it's about the same job.
    """)
    return


@app.cell
def _(data, dataclass):
    @dataclass
    class Store:
        store_id: str
        city: str

        @classmethod
        def from_row(cls, row: dict[str, str]):
            return cls(row["store_id"], cls.normalise_city(row["city"]))

        @staticmethod
        def normalise_city(city: str) -> str:
            return city.strip()

    _row = data.load("stores", size="tiny").iloc[1].to_dict()
    print(Store.from_row(_row))
    print(repr(Store.normalise_city("  Boston  ")))
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Inheritance: a discounted order *is* an order

    A **subclass** starts with the behavior of a parent class. You can change one operation by
    **overriding** it. `super()` gives you access to the parent implementation, so you can reuse
    the original calculation. `@override` tells a type checker to flag a misspelled override.
    It does not validate the name at runtime. This example applies one discount to the order;
    the Harbor dataset can use different discounts per line and adds tax and shipping separately.
    """)
    return


@app.cell
def _(LineItem, Order, Product, dataclass):
    from typing import override

    @dataclass
    class DiscountedOrder(Order):
        discount_pct: float = 0.0

        @property
        @override
        def total(self) -> float:
            return round(super().total * (1 - self.discount_pct), 2)

    _discounted = DiscountedOrder("O003", discount_pct=0.10)
    _discounted.add(LineItem(Product(12.50, "P001", "Harbor Mug"), 2))
    print(f"After 10% off: ${_discounted.total:.2f}")
    print("Still an order?", isinstance(_discounted, Order))
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Abstract base classes: require a method

    An **abstract base class** (`ABC`) states what its subclasses must provide. Mark a method
    with `@abstractmethod` to require an implementation. You cannot create an instance while
    any abstract methods are still missing. Use this when several concrete classes should
    follow the same interface, or set of operations.
    """)
    return


@app.cell
def _():
    from abc import ABC, abstractmethod

    class ShippingPolicy(ABC):
        @abstractmethod
        def fee(self, subtotal: float) -> float:
            """Return the fee for this order."""

    class WebShipping(ShippingPolicy):
        def fee(self, subtotal: float) -> float:
            return 5.99 if subtotal < 50 else 0.0

    try:
        ShippingPolicy()
    except TypeError as _error:
        print("The base class is abstract:", _error)
    print("Web shipping for $35:", WebShipping().fee(35))
    return


@app.cell
def _(L):
    q = L.quiz(
        "Why use `field(default_factory=list)` for order items?",
        ["Each order needs its own list", "It keeps items sorted", "It freezes the order"],
        answer="Each order needs its own list",
        why="The factory is called for each new order, so adding to one order doesn't affect another.",
    )
    q.ui
    return (q,)


@app.cell
def _(q):
    q.feedback()
    return


@app.cell
def _(L):
    L.mistakes(
        [
            (
                "Assigning to `self.quantity` inside its setter",
                "store the value as `self._quantity`",
            ),
            ("Using inheritance for an order's items", "use composition: an order has items"),
            ("Writing `order.total()`", "read a property as `order.total`, without parentheses"),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("101.12")
    return


if __name__ == "__main__":
    app.run()
