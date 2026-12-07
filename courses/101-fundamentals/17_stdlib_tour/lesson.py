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
    L.header("101.17")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Batteries included

    Python's **standard library** ships with every installation. Before you install a third-party
    package, check whether the standard library already solves your problem cleanly.

    This lesson is a guided tour of the modules you will reach for most often in real projects.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## `collections`: specialized containers

    - `Counter`: counts items in any iterable and gives you `.most_common(n)`.
    - `defaultdict`: a dict that creates a default value (like `list` or `int`) for missing keys.
    - `namedtuple`: a lightweight tuple whose fields have names.
    - `deque`: a fast double-ended queue with an optional `maxlen`.
    """)
    return


@app.cell
def _(data):
    from collections import Counter, defaultdict, deque, namedtuple

    items = data.load("order_items")
    counts = Counter(items["product_id"])
    print("Top 3 products:", counts.most_common(3))

    by_order = defaultdict(list)
    for row in items.head(5).itertuples(index=False):
        by_order[row.order_id].append(row.product_id)
    print("Grouped sample:", dict(by_order))

    StoreRef = namedtuple("StoreRef", ["store_id", "region"])
    ref = StoreRef("S001", "Northeast")
    print("NamedTuple:", ref.store_id, ref.region)

    recent = deque(maxlen=3)
    for pid in items["product_id"].head(5):
        recent.append(pid)
    print("Last 3 seen:", list(recent))
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## `itertools`: lazy building blocks for loops

    `itertools` functions return **iterators** (they compute one item at a time instead of
    building huge lists in memory):

    - `batched(iterable, n)` (Python 3.12+): splits data into chunks of size `n`.
    - `pairwise(iterable)`: yields overlapping `(a, b)` pairs.
    - `chain(a, b)`: loops over multiple iterables as one.
    - `accumulate(xs)`: running totals.
    - `groupby(xs, key=...)`: groups *consecutive* items with the same key (sort first!).
    """)
    return


@app.cell
def _():
    import itertools

    order_ids = ["O1", "O2", "O3", "O4", "O5"]
    print("batched(2):", [list(b) for b in itertools.batched(order_ids, 2)])
    print("pairwise:", list(itertools.pairwise([100, 120, 115, 140])))
    print("accumulate:", list(itertools.accumulate([10, 20, 30])))
    print("chain:", list(itertools.chain(["web", "store"], ["mobile_app"])))

    rows = sorted([("web", 50), ("store", 20), ("web", 30)], key=lambda x: x[0])
    grouped = {k: [v for _, v in g] for k, g in itertools.groupby(rows, key=lambda x: x[0])}
    print("groupby:", grouped)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## `functools`: tools for functions

    - `@cache`: remembers return values so repeated calls with the same arguments are instant.
    - `partial(fn, arg)`: freezes some arguments to create a simpler function.
    - `reduce(fn, xs)`: folds a sequence down to one value (prefer `sum`/`min`/`max` when they fit).
    """)
    return


@app.cell
def _():
    from functools import cache, partial, reduce

    @cache
    def tax_rate(state: str) -> float:
        return {"MA": 0.0625, "CA": 0.0725, "OR": 0.0}.get(state, 0.05)

    def apply_discount(price: float, pct: float) -> float:
        return round(price * (1 - pct), 2)

    member_price = partial(apply_discount, pct=0.10)
    print("Tax MA:", tax_rate("MA"), "Cache info:", tax_rate.cache_info())
    print("Member price of $50:", member_price(50.0))
    print("Product via reduce:", reduce(lambda a, b: a * b, [2, 3, 4]))
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## `datetime` and `zoneinfo`: time zones without guesswork

    A **naive** datetime has no time zone. An **aware** datetime carries a `tzinfo`.
    Store timestamps in UTC and convert to a store's local time zone with `zoneinfo.ZoneInfo`
    only when displaying or grouping by local calendar day.
    """)
    return


@app.cell
def _(mo):
    tz_picker = mo.ui.dropdown(
        options=["America/New_York", "America/Chicago", "America/Los_Angeles", "UTC"],
        value="America/New_York",
        label="Store time zone",
    )
    tz_picker
    return (tz_picker,)


@app.cell
def _(mo, tz_picker):
    from datetime import datetime
    from zoneinfo import ZoneInfo

    _utc_ts = datetime.fromisoformat("2025-07-04T18:30:00Z")
    _local_ts = _utc_ts.astimezone(ZoneInfo(tz_picker.value))
    mo.md(f"UTC `{_utc_ts.isoformat()}` -> **{tz_picker.value}**: `{_local_ts.isoformat()}`")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## `statistics`, `random`, and `pathlib`

    - `statistics`: `mean`, `median`, `stdev`, `quantiles` for quick numeric summaries.
    - `random`: pass a seed (`random.Random(42)`) so samples are repeatable.
    - `pathlib.Path`: join paths with `/`, inspect `.suffix`, `.stem`, and `.exists()`.
    """)
    return


@app.cell
def _(data):
    import random
    import statistics
    from pathlib import Path

    orders = data.load("orders")
    sales = orders["net_sales"].tolist()
    print(f"mean=${statistics.mean(sales):.2f}, median=${statistics.median(sales):.2f}")

    rng = random.Random(42)
    print("Seeded sample of 3 order IDs:", rng.sample(orders["order_id"].tolist(), 3))

    p = Path("reports") / "2025" / "sales.xlsx"
    print("Path stem:", p.stem, "suffix:", p.suffix)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## `enum.StrEnum` and `tomllib`

    - `StrEnum` (Python 3.11+) defines a fixed set of allowed string values. Comparing a `StrEnum`
      member to a plain string works directly, and invalid values fail fast.
    - `tomllib` (Python 3.11+) parses TOML config files (like `lesson.toml` and `pyproject.toml`).
    """)
    return


@app.cell
def _():
    import tomllib
    from enum import StrEnum

    class OrderStatus(StrEnum):
        COMPLETED = "completed"
        CANCELLED = "cancelled"

    status = OrderStatus("completed")
    print("Status:", status, "equals 'completed':", status == "completed")

    cfg = tomllib.loads('store = "S001"\nmax_items = 50\n')
    print("Parsed TOML:", cfg)
    return


@app.cell
def _(L):
    q = L.quiz(
        "What must you do before calling `itertools.groupby(rows, key=...)`?",
        [
            "Convert `rows` to a dictionary first",
            "Sort `rows` by the same key so matching items are adjacent",
            "Wrap `rows` in `Counter`",
        ],
        answer="Sort `rows` by the same key so matching items are adjacent",
        why="`itertools.groupby` only groups consecutive items with the same key.",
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
                "Calling `itertools.groupby` on unsorted data",
                "Sort by the same key first, or use `collections.defaultdict(list)` instead.",
            ),
            (
                "Using `random.choice` without a seed in tests",
                "Create a local `random.Random(seed)` so results are deterministic.",
            ),
            (
                "Mixing naive and aware `datetime` objects",
                "Keep timestamps timezone-aware (UTC) and convert with `ZoneInfo` at the edges.",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("101.17")
    return


if __name__ == "__main__":
    app.run()
