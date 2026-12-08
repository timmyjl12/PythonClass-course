import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import time

    import marimo as mo
    import pandas as pd
    import polars as pl

    from pyclass import data
    from pyclass import lesson as L

    return L, data, mo, pd, pl, time


@app.cell
def _(L):
    L.header("102.07")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Why Polars?

    **Polars** is a DataFrame library written in Rust with a clean Python API. It is built for speed and
    clarity:

    - **Multi-threaded by default:** every query uses all your CPU cores.
    - **Expression-based:** you describe *what* to compute, and Polars figures out *how*.
    - **Lazy execution:** you can build a query plan, let Polars optimize it (push filters down, skip
      unused columns), and only read what you need from Parquet.

    We will use Harbor Goods `small` data for the examples, and `medium` (250,000 orders) for the lazy
    scan and speed comparison.
    """)
    return


@app.cell
def _(data, pl):
    orders_pl = pl.read_parquet(data.path("orders", size="small", fmt="parquet"))
    stores_pl = pl.read_parquet(data.path("stores", size="small", fmt="parquet"))
    orders_pl.head(5)
    return orders_pl, stores_pl


@app.cell
def _(mo):
    mo.md(r"""
    ## 1 · Expressions and contexts

    In Polars, an **expression** (`pl.col(...)`) is a recipe for a transformation. Expressions only run
    inside a **context**:

    | Context | What it does |
    |---|---|
    | `.select(...)` | Keep only these columns / computed expressions |
    | `.with_columns(...)` | Add or replace columns, keeping all existing ones |
    | `.filter(...)` | Keep rows where a boolean expression is true |
    | `.group_by(...).agg(...)` | Split into groups and aggregate |

    Because expressions are just objects, you can chain methods on them and run several in parallel.
    """)
    return


@app.cell
def _(orders_pl, pl):
    completed_summary = (
        orders_pl.filter(pl.col("status") == "completed")
        .with_columns((pl.col("order_total") - pl.col("net_sales")).alias("fees_and_tax"))
        .group_by("channel")
        .agg(
            pl.len().alias("orders"),
            pl.col("net_sales").sum().round(2).alias("net_sales"),
            pl.col("fees_and_tax").mean().round(2).alias("avg_fees_tax"),
        )
        .sort("net_sales", descending=True)
    )
    completed_summary
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 2 · Joins and window expressions (`.over()`)

    Polars joins look like SQL: `left.join(right, on="store_id", how="left")`.

    A **window expression** computes an aggregate or rank *within each group* without collapsing the
    rows, just like SQL `OVER (PARTITION BY ...)`. In Polars, you write `.over("region")`.
    """)
    return


@app.cell
def _(orders_pl, pl, stores_pl):
    by_store = (
        orders_pl.filter(pl.col("status") == "completed")
        .group_by("store_id")
        .agg(pl.col("net_sales").sum().round(2).alias("net_sales"))
        .join(stores_pl.select("store_id", "store_name", "region"), on="store_id", how="left")
        .with_columns(
            pl.col("net_sales")
            .rank(method="dense", descending=True)
            .over("region")
            .alias("rank_in_region")
        )
        .sort(["region", "rank_in_region"])
    )
    by_store.head(10)
    return (by_store,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 3 · Lazy mode, `scan_parquet`, and `.explain()`

    `pl.read_parquet(...)` loads the whole file into memory right away (**eager**). `pl.scan_parquet(...)`
    returns a `LazyFrame` — nothing is read yet. When you call `.collect()`, Polars optimizes the query
    plan first:

    - **Projection pushdown:** reads only the columns your query actually uses.
    - **Predicate pushdown:** skips Parquet row groups that cannot match your `.filter()`.

    Call `.explain()` to inspect the optimized plan before running it.
    """)
    return


@app.cell
def _(L, data, pl):
    med_path = data.path("orders", size="medium", fmt="parquet")
    lazy_q = (
        pl.scan_parquet(med_path)
        .filter(pl.col("status") == "completed")
        .with_columns(pl.col("order_date").dt.truncate("1mo").alias("month"))
        .group_by("month")
        .agg(pl.col("net_sales").sum().round(2).alias("net_sales"))
        .sort("month")
    )
    L.explain(lazy_q)  # = print(lazy_q.explain()), with folder paths shortened
    return lazy_q, med_path


@app.cell
def _(lazy_q):
    monthly_med = lazy_q.collect()
    monthly_med.tail(6)
    return (monthly_med,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 4 · Speed comparison: pandas vs Polars on 250,000 orders

    Let us time the same grouped aggregation on the `medium` Parquet file in both pandas and Polars lazy
    mode. Exact numbers vary by machine, but Polars is typically several times faster because it reads
    only 3 columns and aggregates in parallel.
    """)
    return


@app.cell
def _(med_path, pd, pl, time):
    _t0 = time.perf_counter()
    _pdf = pd.read_parquet(med_path)
    _pd_res = (
        _pdf[_pdf["status"] == "completed"]
        .groupby("channel")["net_sales"]
        .sum()
        .sort_values(ascending=False)
    )
    _pd_ms = (time.perf_counter() - _t0) * 1000

    _t1 = time.perf_counter()
    _pl_res = (
        pl.scan_parquet(med_path)
        .filter(pl.col("status") == "completed")
        .group_by("channel")
        .agg(pl.col("net_sales").sum())
        .sort("net_sales", descending=True)
        .collect()
    )
    _pl_ms = (time.perf_counter() - _t1) * 1000

    print(f"pandas (read_parquet + groupby): {_pd_ms:6.1f} ms")
    print(f"polars (scan_parquet + collect): {_pl_ms:6.1f} ms")
    print(f"speedup: {_pd_ms / max(_pl_ms, 0.01):.1f}x")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 5 · pandas ↔ Polars interop

    You do not have to choose one library for a whole project. Both libraries speak Apache Arrow under
    the hood, so converting between them is fast:

    - `pl.from_pandas(pdf)` — pandas DataFrame → Polars DataFrame
    - `df.to_pandas()` — Polars DataFrame → pandas DataFrame

    Use Polars for heavy filtering and aggregation, then `.to_pandas()` when a plotting or ML library
    expects pandas.
    """)
    return


@app.cell
def _(monthly_med, pl):
    _as_pd = monthly_med.tail(4).to_pandas()
    _back_to_pl = pl.from_pandas(_as_pd)
    print("pandas type:", type(_as_pd).__name__, "shape:", _as_pd.shape)
    print("polars type:", type(_back_to_pl).__name__, "shape:", _back_to_pl.shape)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Interactive · Filter by region

    Pick a region to see its stores ranked by completed net sales:
    """)
    return


@app.cell
def _(by_store, mo):
    _regions = sorted(by_store["region"].unique().to_list())
    region_picker = mo.ui.dropdown(options=_regions, value=_regions[0], label="Region")
    region_picker
    return (region_picker,)


@app.cell
def _(by_store, pl, region_picker):
    by_store.filter(pl.col("region") == region_picker.value)
    return


@app.cell
def _(L):
    q = L.quiz(
        "What is the main advantage of pl.scan_parquet() over pl.read_parquet()?",
        [
            "It lets Polars optimize the query (skip unused columns and rows) before reading",
            "It automatically saves the result back to disk",
            "It converts the file to CSV first",
        ],
        answer="It lets Polars optimize the query (skip unused columns and rows) before reading",
        why="scan_parquet creates a LazyFrame so projection and predicate pushdown run before I/O.",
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
                "Calling `df.filter(...)` with pandas syntax `df[df['x'] > 0]`",
                "use expressions: `df.filter(pl.col('x') > 0)`",
            ),
            (
                "Forgetting `.collect()` on a LazyFrame",
                "a `LazyFrame` is a plan, not data — call `.collect()` when you want the result",
            ),
            (
                "Using `pl.read_parquet()` on a huge file when you only need 2 columns",
                "use `pl.scan_parquet()` so Polars skips the other columns",
            ),
            (
                "Expecting `.group_by()` to keep row order",
                "Polars group_by is hash-based; always `.sort(...)` if order matters",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("102.07")
    return


if __name__ == "__main__":
    app.run()
