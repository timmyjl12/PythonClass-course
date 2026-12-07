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
    L.header("101.05")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Why dictionaries?

    A list looks up items by **position** (`basket[0]`). A **dictionary** (`dict`) looks up
    values by a meaningful **key**, such as a product SKU, a store ID, or a channel name.
    """)
    return


@app.cell
def _():
    prices = {
        "Coastal Kettle": 49.99,
        "Harbor Mug": 14.50,
        "Summit Skillet": 64.00,
    }
    print("prices:", prices)
    print("kettle price:", prices["Coastal Kettle"])
    print("how many products:", len(prices))
    return (prices,)


@app.cell
def _(mo):
    mo.md(r"""
    ### Safe lookups with `.get()` and `in`

    Asking for a missing key with `prices["Missing"]` raises a `KeyError`. Use `.get(key, default)`
    when a key might not exist, or check membership with `in` (which checks **keys**, not values).
    """)
    return


@app.cell
def _(prices):
    try:
        _missing = prices["Camping Tent"]
    except KeyError as err:
        print("Bracket lookup failed with KeyError:", err)

    print("Safe .get():", prices.get("Camping Tent", 0.0))
    print("Is 'Harbor Mug' a key?", "Harbor Mug" in prices)
    print("Is 14.50 a key?", 14.50 in prices)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ### Interactive lookup

    Pick a product below to see how `prices.get(product)` behaves.
    """)
    return


@app.cell
def _(mo, prices):
    product_pick = mo.ui.dropdown(
        options=[*prices.keys(), "Unknown Item"],
        value="Coastal Kettle",
        label="Product",
    )
    product_pick
    return (product_pick,)


@app.cell
def _(mo, prices, product_pick):
    _name = product_pick.value
    _price = prices.get(_name)
    _msg = f"`${_price:.2f}`" if _price is not None else "not in catalog (defaulted to `None`)"
    mo.md(f"`prices.get({_name!r})` -> {_msg}")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Create, update, and delete

    Dictionaries are **mutable**. Assigning to a new key adds it; assigning to an existing key
    updates it. Use `pop(key)` or `del d[key]` to remove an entry.
    """)
    return


@app.cell
def _(prices):
    catalog = prices.copy()
    catalog["Nordic Throw"] = 39.00
    catalog["Harbor Mug"] = 16.00
    removed = catalog.pop("Summit Skillet")
    print("removed price:", removed)
    print("updated catalog:", catalog)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Looping with `.items()`

    A dictionary has three views: `.keys()`, `.values()`, and `.items()`. Use `.items()` when
    you need both the key and the value.
    """)
    return


@app.cell
def _(prices):
    for _product, _price in prices.items():
        print(f"{_product:16s}  ${_price:6.2f}")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Nested dictionaries

    Real API payloads and JSON files often put dictionaries inside dictionaries. Chain
    lookups—or `.get()` calls—to reach inner fields safely.
    """)
    return


@app.cell
def _():
    order_doc = {
        "order_id": "ORD-000101",
        "channel": "web",
        "customer": {
            "id": "C0042",
            "name": "Maya Lin",
            "shipping": {"city": "Boston", "state": "MA"},
        },
        "items": [
            {"sku": "HG-KIT-001", "qty": 2, "price": 14.50},
            {"sku": "HG-OUT-007", "qty": 1, "price": 49.99},
        ],
    }
    print("customer city:", order_doc["customer"]["shipping"]["city"])
    print("first item sku:", order_doc["items"][0]["sku"])
    print("zip code (safe):", order_doc.get("customer", {}).get("shipping", {}).get("zip", "N/A"))
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Dict comprehensions & merging with `|`

    A **dict comprehension** builds a new dictionary in one line. Since Python 3.9, `a | b`
    merges two dictionaries into a **new** one, with keys in `b` winning on conflicts.
    """)
    return


@app.cell
def _(prices):
    sale_prices = {k: round(v * 0.9, 2) for k, v in prices.items() if v > 20}
    holiday_overrides = {"Harbor Mug": 12.00, "Gift Box": 9.99}
    merged = prices | holiday_overrides
    print("sale (> $20):", sale_prices)
    print("merged:", merged)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Counting & grouping on Harbor data

    Two patterns appear in almost every data script:

    1. **Counting**: `counts[key] = counts.get(key, 0) + 1` (or `collections.Counter`).
    2. **Grouping**: `groups.setdefault(key, []).append(value)`.
    """)
    return


@app.cell
def _(data):
    from collections import Counter

    orders = data.load("orders")
    channels = orders["channel"].tolist()

    channel_counts: dict[str, int] = {}
    for _ch in channels:
        channel_counts[_ch] = channel_counts.get(_ch, 0) + 1

    print("manual counts:", channel_counts)
    print("Counter top 2:", Counter(channels).most_common(2))
    return (orders,)


@app.cell
def _(orders):
    by_store: dict[str, list[str]] = {}
    for _row in orders[["store_id", "order_id"]].to_dict("records"):
        by_store.setdefault(_row["store_id"], []).append(_row["order_id"])

    for _sid in sorted(by_store):
        print(f"{_sid}: {len(by_store[_sid])} orders (e.g. {by_store[_sid][0]})")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Dictionary as a dispatch table

    Instead of a long chain of `if / elif` branches that map a code to a label, a
    dictionary keeps the mapping in one clean place.
    """)
    return


@app.cell
def _():
    channel_labels = {
        "web": "Online Storefront",
        "mobile": "Mobile App",
        "store": "Retail Location",
    }
    for _code in ["web", "store", "phone"]:
        print(f"{_code:6s} -> {channel_labels.get(_code, 'Other')}")
    return


@app.cell
def _(L):
    q1 = L.quiz(
        "What does `d.get('tax', 0)` return when `'tax'` is NOT in `d`?",
        ["Raises KeyError", "None", "0"],
        answer="0",
        why="`.get(key, default)` returns the default value instead of raising KeyError.",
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
        "Given `a = {'x': 1, 'y': 2}` and `b = {'y': 9, 'z': 3}`, what is `a | b`?",
        ["{'x': 1, 'y': 2, 'z': 3}", "{'x': 1, 'y': 9, 'z': 3}", "TypeError"],
        answer="{'x': 1, 'y': 9, 'z': 3}",
        why="With `a | b`, keys from the right-hand dictionary (`b`) overwrite matching keys in `a`.",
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
                "Using `d[key]` on untrusted data",
                "use `d.get(key, default)` so a missing key does not crash with `KeyError`",
            ),
            (
                "Expecting `value in d` to search values",
                "`in` checks keys only. Use `value in d.values()` if you need values",
            ),
            (
                "Modifying a dict's keys while looping over it",
                "loop over `list(d.keys())` or build a new dict instead",
            ),
            (
                "Mutating a caller's dict with `d.update(other)` when a copy was expected",
                "use `d | other` to return a fresh merged dict",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("101.05")
    return


if __name__ == "__main__":
    app.run()
