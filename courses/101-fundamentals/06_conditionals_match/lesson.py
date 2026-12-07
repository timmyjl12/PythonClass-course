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
    L.header("101.06")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Booleans and comparisons

    Every decision in Python starts with a **boolean**: `True` or `False`. Comparison operators
    (`==`, `!=`, `<`, `<=`, `>`, `>=`) produce booleans, and you can combine them with `and`, `or`,
    and `not`.
    """)
    return


@app.cell
def _():
    net_sales = 42.50
    channel = "web"
    is_online = channel in ("web", "mobile_app")
    qualifies_for_free_shipping = (not is_online) or (net_sales >= 50)
    print("is_online:", is_online)
    print("free shipping?", qualifies_for_free_shipping)
    print("chained comparison (10 <= net_sales < 50):", 10 <= net_sales < 50)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Truthiness

    Python lets you use *any* value in an `if` condition. Empty or zero values are **falsy**:
    `False`, `None`, `0`, `0.0`, `""`, `[]`, `{}`, `set()`. Almost everything else is **truthy**.
    """)
    return


@app.cell
def _():
    for _val in [0, 1, "", "SAVE10", [], ["mug"], None, {}]:
        print(f"{_val!s:10s} -> bool = {bool(_val)}")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## `if` / `elif` / `else` and conditional expressions

    Python checks each branch from top to bottom and runs **only the first** branch whose
    condition is true. For a simple two-way choice, a one-line **conditional expression**
    (`a if cond else b`) keeps code compact.
    """)
    return


@app.cell
def _(mo):
    order_count_slider = mo.ui.slider(0, 15, value=6, label="Customer order count", show_value=True)
    order_count_slider
    return (order_count_slider,)


@app.cell
def _(mo, order_count_slider):
    _n = order_count_slider.value
    if _n >= 10:
        _tier = "Platinum"
    elif _n >= 5:
        _tier = "Gold"
    elif _n >= 2:
        _tier = "Silver"
    else:
        _tier = "Bronze"
    _perk = "Free express shipping" if _tier in ("Gold", "Platinum") else "Standard shipping"
    mo.md(f"**{_n} orders** -> Tier: **{_tier}** ({_perk})")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Structural pattern matching (`match` / `case`)

    Added in Python 3.10, `match` / `case` compares a value against **patterns**:

    - **Literals** (`case "web":`)
    - **OR-patterns** (`case "web" | "mobile_app":`)
    - **Guards** (`case x if x < 50:`)
    - **Sequence patterns** (`case [action, sku]:`)
    - **Mapping patterns** (`case {"event_type": "purchase", "amount": amt}:`)
    """)
    return


@app.cell
def _():
    def route_event(event: dict) -> str:
        match event:
            case {"event_type": "page_view", "page": page}:
                return f"Viewed page {page}"
            case {"event_type": "add_to_cart" | "product_view", "sku": sku}:
                return f"Interacted with {sku}"
            case {"event_type": "purchase", "amount": amt} if amt >= 100:
                return f"High-value purchase (${amt:.2f})"
            case {"event_type": "purchase", "amount": amt}:
                return f"Purchase (${amt:.2f})"
            case _:
                return "Other event"

    # Enriched event dicts (raw Harbor web_events JSONL uses product_id without sku/amount)
    sample_events = [
        {"event_type": "page_view", "page": "/home"},
        {"event_type": "add_to_cart", "sku": "HG-KIT-001"},
        {"event_type": "purchase", "amount": 145.00},
        {"event_type": "purchase", "amount": 29.50},
        {"event_type": "heartbeat"},
    ]
    for _ev in sample_events:
        print(route_event(_ev))
    return


@app.cell
def _(mo):
    mo.md(r"""
    ### Sequence patterns

    `match` can also unpack lists or tuples of different lengths.
    """)
    return


@app.cell
def _():
    for _cmd in [["help"], ["price", "HG-KIT-001"], ["discount", "HG-KIT-001", 15]]:
        match _cmd:
            case ["help"]:
                print("Show help text")
            case ["price", sku]:
                print(f"Look up price for {sku}")
            case ["discount", sku, pct]:
                print(f"Apply {pct}% off {sku}")
            case _:
                print("Unknown command")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## On Harbor data

    Let's verify Harbor Goods' shipping rule on real orders: online orders under $50 pay $5.99,
    store orders pay $0.
    """)
    return


@app.cell
def _(data):
    orders = data.load("orders")
    _paid_shipping = 0
    _free_shipping = 0
    for _row in orders[["channel", "net_sales"]].to_dict("records"):
        match _row:
            case {"channel": "store"}:
                _free_shipping += 1
            case {"net_sales": sales} if sales < 50:
                _paid_shipping += 1
            case _:
                _free_shipping += 1
    print(f"Paid shipping: {_paid_shipping}, Free shipping: {_free_shipping}")
    return


@app.cell
def _(L):
    q1 = L.quiz(
        "Which expression checks if `x` is between 10 and 20 (inclusive)?",
        ["10 <= x <= 20", "10 <= x or x <= 20", "x in (10, 20)"],
        answer="10 <= x <= 20",
        why="Python supports chained comparisons; `10 <= x <= 20` means `10 <= x and x <= 20`.",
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
        "What is `bool([])`?",
        ["True", "False", "Raises TypeError"],
        answer="False",
        why="Empty collections (`[]`, `{}`, `set()`, `''`) are falsy in Python.",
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
                "Writing `if channel == 'web' or 'mobile':`",
                "`'mobile'` is always truthy! Write `if channel in ('web', 'mobile'):`",
            ),
            (
                "Using `=` instead of `==` in a condition",
                "`=` assigns a variable; `==` compares two values",
            ),
            (
                "Checking `if x == None:` instead of `is`",
                "always write `if x is None:` or `if x is not None:`",
            ),
            (
                "Putting a general `case _:` before specific cases in `match`",
                "`case _:` matches everything, so it must come last",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("101.06")
    return


if __name__ == "__main__":
    app.run()
