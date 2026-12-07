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
    L.header("101.07")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## `for` loops, `range`, `enumerate`, and `zip`

    A `for` loop repeats a block once for each item in a sequence (a list, string, dict, or
    `range`). Use `enumerate()` when you need both the index and the item, and `zip()` to walk
    two sequences side by side.
    """)
    return


@app.cell
def _():
    skus = ["HG-KIT-001", "HG-HOM-002", "HG-OUT-003"]
    prices = [49.99, 14.50, 64.00]

    for _i, _sku in enumerate(skus, start=1):
        print(f"#{_i}: {_sku}")

    for _sku, _price in zip(skus, prices, strict=True):
        print(f"{_sku} costs ${_price:.2f}")
    return prices, skus


@app.cell
def _(mo):
    mo.md(r"""
    ### Interactive: accumulating loop

    Move the slider to see how a running total builds up step by step over daily sales.
    """)
    return


@app.cell
def _(mo):
    days_slider = mo.ui.slider(1, 5, value=3, label="Days to include", show_value=True)
    days_slider
    return (days_slider,)


@app.cell
def _(days_slider, mo):
    _daily = [120.0, 85.5, 210.0, 95.0, 150.0]
    _running = []
    _acc = 0.0
    for _amt in _daily[: days_slider.value]:
        _acc += _amt
        _running.append(round(_acc, 2))
    mo.md(f"Daily: `{_daily[: days_slider.value]}` → Running totals: `{_running}`")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## `while`, `break`, `continue`, and loop `else`

    - `while` repeats as long as a condition stays true.
    - `break` exits the loop immediately.
    - `continue` skips the rest of the current iteration.
    - A loop's `else:` block runs **only if the loop finished without hitting `break`**.
    """)
    return


@app.cell
def _():
    order_totals = [22.0, 48.0, 115.0, 31.0]
    for _idx, _total in enumerate(order_totals):
        if _total < 0:
            continue
        if _total > 100:
            print(f"Found first order > $100 at index {_idx}: ${_total:.2f}")
            break
    else:
        print("No order exceeded $100")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## The walrus operator (`:=`)

    Added in Python 3.8, `:=` assigns a value *inside* an expression—handy in `while` loops
    and comprehensions to avoid computing the same expression twice.
    """)
    return


@app.cell
def _():
    raw_totals = [12.0, 45.0, 80.0, 125.0]
    big_after_discount = [
        discounted for t in raw_totals if (discounted := round(t * 0.85, 2)) >= 50
    ]
    print("big_after_discount:", big_after_discount)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Comprehensions and generator expressions

    Comprehensions build a new **list**, **dict**, or **set** in one readable expression.
    Replace `[...]` with `(...)` to get a **generator expression**, which produces items lazily
    one at a time—ideal for `sum()`, `any()`, and `all()`.
    """)
    return


@app.cell
def _(prices, skus):
    doubled = [round(p * 2, 2) for p in prices]
    price_map = {s: p for s, p in zip(skus, prices, strict=True)}
    prefixes = {s.split("-")[1] for s in skus}
    total_cost = sum(p for p in prices if p > 20)
    print("doubled:", doubled)
    print("price_map:", price_map)
    print("prefixes:", prefixes)
    print("sum of prices > $20:", total_cost)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## `any`, `all`, `min`, `max` with `key=`

    Python's built-in reductions replace many hand-written loops. Pass `key=` to `min()` or
    `max()` to compare dicts or tuples by a specific field.
    """)
    return


@app.cell
def _(data):
    products = data.load("products")[["product_name", "list_price"]].to_dict("records")
    print("any over $200?", any(p["list_price"] > 200 for p in products))
    print("all positive?", all(p["list_price"] > 0 for p in products))
    priciest = max(products, key=lambda p: p["list_price"])
    cheapest = min(products, key=lambda p: p["list_price"])
    print("priciest:", priciest)
    print("cheapest:", cheapest)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## When NOT to loop (pandas preview)

    For small Python lists and dicts, loops and comprehensions are fast and clear. When you
    have a table of 100,000 rows, pandas vectorised operations do the loop in C—often 50x faster.
    """)
    return


@app.cell
def _(data):
    orders = data.load("orders")
    web_revenue = orders.loc[orders["channel"] == "web", "order_total"].sum()
    print(f"Web revenue (tiny dataset): ${web_revenue:,.2f}")
    return


@app.cell
def _(L):
    q1 = L.quiz(
        "When does the `else:` block on a `for` loop run?",
        [
            "Whenever the loop finishes normally (no break)",
            "Whenever the loop hits break",
            "Only if the sequence is empty",
        ],
        answer="Whenever the loop finishes normally (no break)",
        why="Think of loop `else` as 'no-break': it runs if the loop completed without breaking.",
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
        "Which is a generator expression (lazy, no list built in memory)?",
        ["[x * 2 for x in nums]", "(x * 2 for x in nums)", "{x * 2 for x in nums}"],
        answer="(x * 2 for x in nums)",
        why="Parentheses create a generator expression; square brackets build a list and braces build a set.",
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
                "Looping with `for i in range(len(items)):` just to get `items[i]`",
                "loop directly (`for item in items:`) or use `enumerate(items)` when you need the index",
            ),
            (
                "Writing a 3-line nested comprehension that nobody can read",
                "use a normal `for` loop when a comprehension gets hard to read",
            ),
            (
                "Forgetting to update the loop variable in a `while` loop",
                "that creates an infinite loop; make sure the condition moves toward `False`",
            ),
            (
                "Reusing a generator expression twice",
                "a generator is exhausted after one pass; convert to `list(...)` if you need it twice",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("101.07")
    return


if __name__ == "__main__":
    app.run()
