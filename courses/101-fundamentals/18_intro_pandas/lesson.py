import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import tempfile
    import time
    from pathlib import Path

    import marimo as mo
    import pandas as pd

    from pyclass import data
    from pyclass import lesson as L

    return L, Path, data, mo, pd, tempfile, time


@app.cell
def _(L):
    L.header("101.18")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Series vs DataFrame

    **pandas** is Python's standard library for tabular data — think spreadsheets or SQL tables
    that you can script and repeat.

    Two core objects do almost all the work:

    - A **Series** is a single labelled column (one dimension).
    - A **DataFrame** is a whole table made of Series that share the same row index (two dimensions).
    """)
    return


@app.cell
def _(pd):
    _prices = pd.Series([19.99, 49.50, 12.00], name="list_price")
    print("Series:")
    print(_prices)

    _mini = pd.DataFrame(
        {
            "product": ["Harbor Mug", "Coastal Kettle", "Camp Lantern"],
            "list_price": [19.99, 49.50, 12.00],
        }
    )
    print("\nDataFrame:")
    print(_mini)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Loading Harbor Goods tables

    `data.load(...)` returns a pandas DataFrame. Let's load `orders` and `stores` and inspect
    their shape, column types, first rows, and summary statistics.
    """)
    return


@app.cell
def _(data):
    orders = data.load("orders")
    stores = data.load("stores")
    print("orders shape:", orders.shape)
    print("stores shape:", stores.shape)
    print("\ndtypes:")
    print(orders.dtypes.head(8))
    return orders, stores


@app.cell
def _(orders):
    print("First 5 rows:")
    print(orders[["order_id", "order_date", "channel", "status", "net_sales"]].head())
    print("\nNumeric summary:")
    print(orders[["item_count", "net_sales", "order_total"]].describe().round(2))
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Selecting columns, `.loc`, and `.iloc`

    - `df["col"]` returns a **Series**.
    - `df[["col1", "col2"]]` returns a **DataFrame**.
    - `.loc[rows, cols]` selects by **label** (index name, column name, or boolean mask).
    - `.iloc[rows, cols]` selects by **integer position** (0-based, like Python lists).
    """)
    return


@app.cell
def _(orders):
    print("First 3 rows via .iloc:")
    print(orders.iloc[:3, :4])
    print("\nRows 0..2, named columns via .loc:")
    print(orders.loc[0:2, ["order_id", "channel", "net_sales"]])
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Boolean filters and sorting

    A comparison like `orders["status"] == "completed"` produces a Series of `True`/`False`.
    Pass it into `orders[...]` to keep only the matching rows. Combine conditions with `&` (and)
    and `|` (or), wrapping each condition in parentheses.
    """)
    return


@app.cell
def _(orders):
    big_web = orders[(orders["status"] == "completed") & (orders["channel"] == "web")].sort_values(
        "net_sales", ascending=False
    )
    print("Top 5 completed web orders:")
    print(big_web[["order_id", "order_date", "net_sales"]].head())
    return


@app.cell
def _(mo, orders):
    channel_pick = mo.ui.dropdown(
        options=sorted(orders["channel"].unique().tolist()),
        value="web",
        label="Filter by channel",
    )
    channel_pick
    return (channel_pick,)


@app.cell
def _(channel_pick, mo, orders):
    _sub = orders[orders["channel"] == channel_pick.value]
    mo.md(
        f"Channel **`{channel_pick.value}`**: **{len(_sub)}** orders, "
        f"total net sales **${_sub['net_sales'].sum():,.2f}**, "
        f"average **${_sub['net_sales'].mean():,.2f}**."
    )
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Adding columns without mutating the original

    Always `.copy()` a DataFrame (or use `.assign(...)`) when you add columns inside a function,
    so callers are not surprised by mutated inputs.
    """)
    return


@app.cell
def _(orders, pd):
    orders_with_month = orders.assign(
        month=pd.to_datetime(orders["order_date"]).dt.strftime("%Y-%m"),
        is_high_value=orders["net_sales"] >= 200,
    )
    print(orders_with_month[["order_id", "order_date", "month", "is_high_value"]].head(4))
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## `value_counts`, `groupby`, and `merge`

    - `value_counts()` counts how often each category appears (pass `normalize=True` for shares).
    - `groupby(...)` splits the table into groups and aggregates each group.
    - `merge(...)` joins two tables on a shared key, just like SQL `JOIN`.
    """)
    return


@app.cell
def _(orders, stores):
    print("Channel counts:")
    print(orders["channel"].value_counts())

    _joined = orders.merge(stores[["store_id", "region"]], on="store_id", how="left")
    _by_region = (
        _joined[_joined["status"] == "completed"]
        .groupby("region", as_index=False)["net_sales"]
        .sum()
        .sort_values("net_sales", ascending=False)
    )
    print("\nCompleted net sales by region:")
    print(_by_region.to_string(index=False))
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Missing values (`isna`, `fillna`) and saving to CSV

    Guest orders have no `customer_id`, so pandas stores `NaN` (not a number / missing).
    You can count missing values with `.isna().sum()` and replace them with `.fillna(...)`.

    To save a result to CSV, use `to_csv(path, index=False)`. Here we write into a temporary
    directory so we never clutter the repository.
    """)
    return


@app.cell
def _(Path, orders, pd, tempfile):
    print("Missing customer_id count:", int(orders["customer_id"].isna().sum()))
    _filled = orders["customer_id"].fillna("GUEST")
    print("Sample filled customer_id:", _filled.head(5).tolist())

    with tempfile.TemporaryDirectory() as _tmp:
        _out = Path(_tmp) / "summary.csv"
        orders.head(5).to_csv(_out, index=False)
        _back = pd.read_csv(_out)
        print(f"Wrote and read back {len(_back)} rows from {_out.name}")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Method chaining & vectorised vs loop

    **Method chaining** writes a pipeline as one readable sequence of steps in parentheses.
    **Vectorisation** runs arithmetic across an entire column in compiled C code instead of a
    Python `for` loop — it is both shorter and much faster.
    """)
    return


@app.cell
def _(orders, time):
    _t0 = time.perf_counter()
    _loop_total = sum(row.net_sales + row.tax_amount for row in orders.itertuples())
    _t_loop = (time.perf_counter() - _t0) * 1000

    _t1 = time.perf_counter()
    _vec_total = float((orders["net_sales"] + orders["tax_amount"]).sum())
    _t_vec = (time.perf_counter() - _t1) * 1000

    print(f"Loop:       {_loop_total:,.2f} in {_t_loop:.2f} ms")
    print(f"Vectorised: {_vec_total:,.2f} in {_t_vec:.2f} ms")
    return


@app.cell
def _(L):
    L.mistakes(
        [
            (
                "Using `and` / `or` inside a DataFrame filter (`(df.a > 1) and (df.b < 2)`)",
                "Use `&` and `|` with parentheses around each comparison: `(df['a'] > 1) & (df['b'] < 2)`.",
            ),
            (
                "Mutating a DataFrame passed into a function",
                "Call `df = df.copy()` or use `df.assign(...)` so the caller's table stays intact.",
            ),
            (
                "Forgetting `index=False` in `to_csv`",
                "Without it, pandas writes an extra unnamed 0, 1, 2... column into your CSV.",
            ),
            (
                "Looping row-by-row with `iterrows()` for simple math",
                "Use vectorised column operations like `df['a'] + df['b']` instead.",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("101.18")
    return


if __name__ == "__main__":
    app.run()
