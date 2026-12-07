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
    L.header("101.08")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Defining functions (`def`, `return`, docstrings, type hints)

    A **function** gives a name to a reusable piece of logic. Add **type hints** so readers and
    tools know what types go in and come out, and a **docstring** to explain *what* it does.
    """)
    return


@app.cell
def _():
    def line_total(qty: int, unit_price: float, discount_pct: float = 0.0) -> float:
        """Return the net line total rounded to 2 decimal places."""
        return round(qty * unit_price * (1 - discount_pct), 2)

    print("positional:", line_total(2, 14.50))
    print("keyword:", line_total(qty=2, unit_price=14.50, discount_pct=0.10))
    return (line_total,)


@app.cell
def _(mo):
    mo.md(r"""
    ### Interactive: default parameters in action

    Adjust the discount slider to see `line_total(qty=3, unit_price=49.99, discount_pct=...)`.
    """)
    return


@app.cell
def _(mo):
    disc_slider = mo.ui.slider(0, 50, step=5, value=10, label="Discount (%)", show_value=True)
    disc_slider
    return (disc_slider,)


@app.cell
def _(disc_slider, line_total, mo):
    _net = line_total(3, 49.99, discount_pct=disc_slider.value / 100)
    mo.md(f"3 x $49.99 with **{disc_slider.value}%** off = **${_net:.2f}**")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## The mutable-default trap

    Default values are evaluated **once** when Python defines the function—not each time you
    call it. Never write `def add(item, cart=[]):`. Always default to `None` and create a fresh
    list inside.
    """)
    return


@app.cell
def _():
    def safe_add(item: str, cart: list[str] | None = None) -> list[str]:
        if cart is None:
            cart = []
        cart.append(item)
        return cart

    print("call 1:", safe_add("mug"))
    print("call 2:", safe_add("kettle"))
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## `*args`, `**kwargs`, and keyword-only parameters (`*`)

    - `*args` collects extra positional arguments into a **tuple**.
    - `**kwargs` collects extra keyword arguments into a **dict**.
    - A bare `*` forces every parameter after it to be passed by **name** (great for flags).
    """)
    return


@app.cell
def _():
    def format_receipt(*items: str, currency: str = "$", **meta: object) -> str:
        body = ", ".join(items)
        extra = " | ".join(f"{k}={v}" for k, v in meta.items())
        return f"[{currency}] {body} ({extra})"

    print(format_receipt("Mug", "Kettle", currency="USD", store="S001", channel="web"))
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Scope (LEGB) and closures

    Python looks up names in **LEGB** order: **L**ocal -> **E**nclosing -> **G**lobal -> **B**uilt-in.
    When an inner function remembers a variable from its enclosing function, that is a **closure**.
    """)
    return


@app.cell
def _():
    def make_tax_calculator(rate: float):
        def add_tax(amount: float) -> float:
            return round(amount * (1 + rate), 2)

        return add_tax

    ma_tax = make_tax_calculator(0.0625)
    print("$100 with MA tax:", ma_tax(100.0))
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Functions as values, `lambda`, and `sorted(key=)`

    Functions are ordinary objects: you can pass them to `sorted()`, `min()`, or `max()`. A
    `lambda` is a tiny one-line anonymous function, handy for `key=`.
    """)
    return


@app.cell
def _(data):
    products = data.load("products")[["product_name", "list_price"]].to_dict("records")
    top3 = sorted(products, key=lambda p: p["list_price"], reverse=True)[:3]
    for _p in top3:
        print(f"{_p['product_name']:30s} ${_p['list_price']:6.2f}")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Pure functions vs side effects — composing on Harbor orders

    A **pure function** depends only on its inputs and does not mutate outside state. Small pure
    functions compose cleanly into a readable pipeline.
    """)
    return


@app.cell
def _(data):
    def is_web(row: dict) -> bool:
        return row["channel"] == "web"

    def order_total(row: dict) -> float:
        return float(row["order_total"])

    orders = data.load("orders")[["order_id", "channel", "order_total"]].to_dict("records")
    web_orders = [r for r in orders if is_web(r)]
    biggest_web = max(web_orders, key=order_total)
    print(
        f"Web orders: {len(web_orders)}, largest: {biggest_web['order_id']} (${biggest_web['order_total']:.2f})"
    )
    return


@app.cell
def _(L):
    q1 = L.quiz(
        "Why is `def f(x, items=[]):` a bug in Python?",
        [
            "It is a SyntaxError",
            "All calls share and mutate the same default list",
            "Lists cannot be passed to functions",
        ],
        answer="All calls share and mutate the same default list",
        why="Default arguments are created once at `def` time, so mutating `items` leaks across calls.",
    )
    q1.ui
    return (q1,)


@app.cell
def _(q1):
    q1.feedback()
    return


@app.cell
def _(L):
    q2 = L.quiz(
        "What does `def f(a, *, b=1):` enforce?",
        [
            "`b` must be passed as a keyword argument",
            "`a` can be omitted",
            "`f` accepts unlimited arguments",
        ],
        answer="`b` must be passed as a keyword argument",
        why="A bare `*` makes all following parameters keyword-only.",
    )
    q2.ui
    return (q2,)


@app.cell
def _(q2):
    q2.feedback()
    return


@app.cell
def _(L):
    L.mistakes(
        [
            (
                "Using `print(...)` instead of `return ...` in a function",
                "`print` shows text on screen and returns `None`; `return` hands the value back to the caller",
            ),
            (
                "Using a mutable default like `items=[]` or `cfg={}`",
                "default to `None` and create a fresh list/dict inside the function",
            ),
            (
                "Mutating a list or dict passed in as an argument without telling the caller",
                "make a copy or document the mutation clearly",
            ),
            (
                "Writing complex multi-step logic inside a `lambda`",
                "use a normal `def` with a clear name whenever it is more than a short expression",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("101.08")
    return


if __name__ == "__main__":
    app.run()
