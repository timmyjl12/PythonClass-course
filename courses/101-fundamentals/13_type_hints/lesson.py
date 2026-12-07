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
    L.header("101.13")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Hints describe what goes in and what comes out

    A **type hint**, or annotation, records the kind of value your code expects. Write
    `name: type` on a parameter and `-> type` for the return value. `list[int]` means a list of
    integers. `dict[str, int]` means string keys and integer values. The types inside brackets
    describe the contents of the collection.
    """)
    return


@app.cell
def _():
    def item_counts(quantities: list[int]) -> dict[str, int]:
        return {"lines": len(quantities), "units": sum(quantities)}

    print(item_counts([2, 1, 4]))
    return (item_counts,)


@app.cell
def _(mo):
    mo.md(r"""
    ## A union lets more than one type through

    A **union** uses `|` to mean “or”. `str | None` means a string or the Python value `None`.
    `typing.Optional[str]` is another spelling of the same hint, common in older code.
    Neither spelling gives the argument a default. To let callers omit it, also write `= None`.
    """)
    return


@app.cell
def _():
    def shipping_label(store_id: str | None = None) -> str:
        if store_id is None:
            return "No store assigned"
        return f"Ship from {store_id}"

    print(shipping_label("S001"))
    print(shipping_label())
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Records with `TypedDict` and choices with `Literal`

    `TypedDict` describes which keys a dictionary should have and the type of each value.
    `Literal["web", "store"]` limits a hint to those exact choices, not any string.
    The example builds a small routing record from a Harbor order. At runtime the record is
    an ordinary dictionary. Validate external input yourself; the hints don't validate it.
    """)
    return


@app.cell
def _(data):
    from typing import Literal, TypedDict

    class OrderRoute(TypedDict):
        order_id: str
        method: Literal["ship", "pickup"]

    _row = data.load("orders", size="tiny").iloc[0]
    _route: OrderRoute = {
        "order_id": _row["order_id"],
        "method": "pickup" if _row["channel"] == "store" else "ship",
    }
    print(_route)
    print("Runtime type:", type(_route).__name__)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## `Callable`: a function as an argument

    `Callable[[float], str]` describes a function that takes one `float` and returns a string.
    Give the expected parameter types in the inner brackets. The function below leaves the
    choice of formatting up to its caller.
    """)
    return


@app.cell
def _():
    from collections.abc import Callable

    def show_price(price: float, formatter: Callable[[float], str]) -> str:
        return formatter(price)

    def dollars(amount: float) -> str:
        return f"${amount:.2f}"

    print(show_price(19.5, dollars))
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## `Protocol`: describe the behavior you need

    A **protocol** tells a type checker which methods an object needs. A function printing
    a tote's label only needs `.label()`. A matching class doesn't have to inherit from the
    protocol. This is called **structural typing**: the methods matter, not the family tree.
    """)
    return


@app.cell
def _():
    from typing import Protocol

    class Labelled(Protocol):
        def label(self) -> str: ...

    class Tote:
        def label(self) -> str:
            return "Harbor Goods · pickup"

    def print_label(item: Labelled) -> None:
        print(item.label())

    print_label(Tote())
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Type parameters and aliases (Python 3.12+)

    A **generic** function works with many types while keeping a relationship between them.
    PEP 695 added `[T]` after the function name. Here, if the list contains strings, the result
    is a string or `None`. If it contains integers, the result is an integer or `None`.
    A **type alias** (`type ProductIds = list[str]`) is a shorter name for a type, not a new
    runtime class.
    """)
    return


@app.cell
def _():
    type ProductIds = list[str]

    def first[T](xs: list[T]) -> T | None:
        return xs[0] if xs else None

    _ids: ProductIds = ["P001", "P002"]
    print(first(_ids), first([2, 4]), first([]))
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## `Self`: return the same kind of object

    In a class, `typing.Self` means the type of the current instance (or the calling class
    in a class method). For example, an `add` method can return `self` so you can call `add`
    again on the result. That's called **method chaining**.
    """)
    return


@app.cell
def _():
    from typing import Self

    class PickList:
        def __init__(self) -> None:
            self.ids: list[str] = []

        def add(self, product_id: str) -> Self:
            self.ids.append(product_id)
            return self

    print(PickList().add("P001").add("P002").ids)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Inspect hints, but validate separately

    `typing.get_type_hints` reads and resolves annotations into a dictionary. Python does not
    check those types when you call a function. Try the float list below: it runs even though
    it doesn't match the annotation. A **static type checker** such as Pyright or mypy can flag
    this mismatch before you run the code. Use runtime checks when you need to reject bad input.
    """)
    return


@app.cell
def _(item_counts):
    from typing import get_type_hints

    print("Hints:", get_type_hints(item_counts))
    print("Python still runs this call:", item_counts([1.5, 2.5]))
    return


@app.cell
def _(L):
    q = L.quiz(
        "Will a field marked `Literal['ship', 'pickup']` reject `'drive'` at runtime?",
        ["Yes, automatically", "No, add validation if you need to reject it"],
        answer="No, add validation if you need to reject it",
        why="Type hints inform readers and type checkers; they do not enforce allowed values at runtime.",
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
                "Treating `X | None` as an argument default",
                "use `= None` as well if it can be omitted",
            ),
            (
                "Calling `isinstance(row, OrderRoute)`",
                "a TypedDict is a hint; check actual keys and values",
            ),
            ("Expecting hints to convert `'3'` to `3`", "parse or validate the value explicitly"),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("101.13")
    return


if __name__ == "__main__":
    app.run()
