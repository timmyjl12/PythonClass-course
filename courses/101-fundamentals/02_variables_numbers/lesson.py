import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import math
    import statistics
    from decimal import Decimal

    import marimo as mo

    from pyclass import data
    from pyclass import lesson as L

    return Decimal, L, data, math, mo, statistics


@app.cell
def _(L):
    L.header("101.02")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Variables: naming values

    A **variable** is a name that points to a value. You create one with `=` (read it as "gets", not "equals").
    Good variable names use `snake_case`: lowercase words joined by underscores.
    """)
    return


@app.cell
def _():
    item_name = "Ceramic Mug"
    unit_price = 14.50
    quantity = 3
    line_cost = unit_price * quantity
    print(item_name, "x", quantity, "=", line_cost)
    return item_name, line_cost, quantity, unit_price


@app.cell
def _(mo):
    mo.md(r"""
    ## Four everyday types: `int`, `float`, `bool`, `None`

    - **`int`** — whole numbers (`0`, `42`, `-7`).
    - **`float`** — numbers with a decimal point (`14.50`, `3.14`).
    - **`bool`** — truth values: `True` or `False`.
    - **`None`** — "nothing here yet" (for example, a missing discount).

    Use `type(value)` to check what type Python sees.
    """)
    return


@app.cell
def _():
    samples = [42, 14.50, True, None]
    for _val in samples:
        print(f"{_val!r:>8}  ->  {type(_val).__name__}")
    return (samples,)


@app.cell
def _(mo):
    mo.md(r"""
    ## Arithmetic operators

    Python has the usual `+`, `-`, `*`, `/`, plus three more that show up all the time:

    | Operator | Meaning | Example | Result |
    |---|---|---|---|
    | `/` | true division (always a `float`) | `7 / 2` | `3.5` |
    | `//` | floor division (whole number) | `7 // 2` | `3` |
    | `%` | remainder (modulo) | `7 % 2` | `1` |
    | `**` | power (exponent) | `2 ** 3` | `8` |
    """)
    return


@app.cell
def _():
    print("7 / 2  =", 7 / 2)
    print("7 // 2 =", 7 // 2)
    print("7 % 2  =", 7 % 2)
    print("2 ** 3 =", 2**3)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Operator precedence

    Python follows standard math order: parentheses `()` first, then `**`, then `* / // %`, then `+ -`.
    When in doubt, **add parentheses** — they make your intent obvious to the next reader.
    """)
    return


@app.cell
def _():
    print("2 + 3 * 4   =", 2 + 3 * 4)
    print("(2 + 3) * 4 =", (2 + 3) * 4)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Floating-point surprises and `Decimal`

    Computers store `float` values in binary. Just as `1/3` repeats forever in base 10 (`0.333...`), `0.1` repeats
    forever in base 2. That leads to tiny rounding artifacts like `0.1 + 0.2 == 0.30000000000000004`.

    - For everyday display, `round(x, 2)` or f-string formatting is enough.
    - For **exact money math**, use `decimal.Decimal` (passed as a string, like `Decimal("0.10")`).
    """)
    return


@app.cell
def _(Decimal):
    print("float:  0.1 + 0.2 =", 0.1 + 0.2)
    print("round:  round(0.1 + 0.2, 2) =", round(0.1 + 0.2, 2))
    print("Decimal:", Decimal("0.1") + Decimal("0.2"))
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## `math` and `statistics` from the standard library

    Python ships with `math` (rounding up/down, square roots, `pi`) and `statistics` (mean, median) built in.
    Let's run them on real Harbor Goods order totals.
    """)
    return


@app.cell
def _(data, math, statistics):
    order_totals = data.load("orders")["order_total"].tolist()
    avg_total = statistics.mean(order_totals)
    med_total = statistics.median(order_totals)
    print(f"Orders: {len(order_totals)}")
    print(
        f"Mean:   ${avg_total:,.2f}  (ceil: {math.ceil(avg_total)}, floor: {math.floor(avg_total)})"
    )
    print(f"Median: ${med_total:,.2f}")
    return avg_total, med_total, order_totals


@app.cell
def _(mo):
    mo.md(r"""
    ## Formatting numbers and converting types

    Format specs inside an f-string control how numbers look without changing their value:
    - `f"{x:,.2f}"` — thousands comma + 2 decimal places.
    - `f"{rate:.1%}"` — percentage with 1 decimal place.

    And when a number arrives as text (like from a CSV or user input), convert it with `int("42")` or `float("19.99")`.
    """)
    return


@app.cell
def _():
    revenue = 12345.678
    margin = 0.245
    print(f"Revenue: ${revenue:,.2f}")
    print(f"Margin:  {margin:.1%}")
    print("int('42') + 8 =", int("42") + 8)
    print("float('3.5') * 2 =", float("3.5") * 2)
    return margin, revenue


@app.cell
def _(mo):
    mo.md(r"""
    ## Interactive: price x quantity x discount calculator

    Move the sliders below to see how quantity and discount affect the line total.
    Harbor Goods stores `discount_pct` as a **fraction** from `0.0` to `1.0` (`0.10` = 10% off),
    so we convert the slider's whole percentage once at the UI boundary (`disc_slider.value / 100`).
    """)
    return


@app.cell
def _(mo):
    price_slider = mo.ui.slider(5, 100, step=5, value=25, label="Unit price ($)", show_value=True)
    qty_slider = mo.ui.slider(1, 20, step=1, value=4, label="Quantity", show_value=True)
    disc_slider = mo.ui.slider(0, 50, step=5, value=10, label="Discount (%)", show_value=True)
    mo.vstack([price_slider, qty_slider, disc_slider])
    return disc_slider, price_slider, qty_slider


@app.cell
def _(disc_slider, mo, price_slider, qty_slider):
    _gross = price_slider.value * qty_slider.value
    _discount_pct = disc_slider.value / 100
    _net = round(_gross * (1 - _discount_pct), 2)
    _saved = round(_gross - _net, 2)
    mo.md(
        f"**Subtotal:** ${_gross:,.2f}  |  **Discount ({disc_slider.value}%):** -${_saved:,.2f}  |  "
        f"**Line total:** **${_net:,.2f}**"
    )
    return


@app.cell
def _(L):
    q = L.quiz(
        "What does `17 // 5` evaluate to in Python?",
        ["3.4", "3", "2"],
        answer="3",
        why="`//` is floor division: 5 goes into 17 three whole times (with remainder `17 % 5 == 2`).",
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
                "Comparing floats directly with `0.1 + 0.2 == 0.3`",
                "use `math.isclose(a, b)` or `round()`, or `Decimal` for exact money",
            ),
            (
                "Using `^` for exponentiation (like `2 ^ 3`)",
                "in Python `^` is bitwise XOR; use `2 ** 3` for powers",
            ),
            (
                "Forgetting to convert text input before doing math",
                "`'10' + '5'` is `'105'`; wrap with `int(...)` or `float(...)` first",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("101.02")
    return


if __name__ == "__main__":
    app.run()
