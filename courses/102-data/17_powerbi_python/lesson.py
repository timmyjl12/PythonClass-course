import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import tempfile
    from pathlib import Path

    import marimo as mo
    import matplotlib.pyplot as plt
    import pandas as pd

    from pyclass import data
    from pyclass import lesson as L

    return L, Path, data, mo, pd, plt, tempfile


@app.cell
def _(L):
    L.header("102.17")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Where Python fits with Power BI

    Power BI excels at interactive dashboards, row-level security, and sharing reports across an
    organisation. Python excels at messy data cleaning, complex transforms, and statistical modelling.
    You do not have to choose one — they work best together in four places:

    | Integration point | What Python does | Best for |
    |---|---|---|
    | **Upstream data prep** | Clean, join, and export Parquet/CSV (or Delta) tables that Power BI imports | Production pipelines — fast, testable, version-controlled |
    | **Python script data source** | Run a Python script inside Power Query (`Get Data → Python script`) | Quick prototypes when no external pipeline exists |
    | **Python visual** | Render a `matplotlib` chart from the filtered `dataset` DataFrame | Statistical plots Power BI lacks natively (violin, KDE, regression) |
    | **Semantic model (Fabric)** | Read/write Power BI tables and DAX measures from notebooks via **Semantic Link** (`sempy`) | Data science on governed BI metrics |

    You do **not** need Power BI Desktop installed to run this lesson. Every step runs in pure Python.
    (The legacy `102/PowerBI/PowerBI 102 PBIX File.pbix` is archived; this lesson replaces it with reproducible code.)
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 1 · Star schema basics

    Power BI's engine (VertiPaq) is designed for a **star schema**:

    - **Fact tables** hold measurable events (one row per order line, transaction, or snapshot) with
      numeric measures (`quantity`, `net_amount`) and foreign keys (`product_id`, `store_id`, `order_date`).
    - **Dimension tables** hold descriptive attributes (`product_name`, `category`, `region`, `month_name`)
      used to filter and slice the facts. Each dimension has a unique key.

    Let's load Harbor Goods (`small`) and shape it into four star-schema tables:
    `fact_sales`, `dim_product`, `dim_store`, and `dim_date`.
    """)
    return


@app.cell
def _(data):
    orders = data.load("orders", size="small")
    items = data.load("order_items", size="small")
    products = data.load("products", size="small")
    stores = data.load("stores", size="small")
    print(
        f"Loaded: {len(orders):,} orders, {len(items):,} items, "
        f"{len(products):,} products, {len(stores):,} stores"
    )
    return items, orders, products, stores


@app.cell
def _(mo):
    mo.md(r"""
    ## 2 · Building `fact_sales`, `dim_product`, and `dim_store`

    Keep `fact_sales` narrow: only keys and numbers, and only **completed** orders.
    In `dim_product`, add a sequential integer **surrogate key** (`product_key = 1, 2, ...`).
    Integer keys compress better and join faster in Power BI than long text SKUs.
    """)
    return


@app.cell
def _(items, orders, products, stores):
    _done = orders[orders["status"] == "completed"][
        ["order_id", "order_date", "store_id", "customer_id", "channel"]
    ]
    fact_sales = items.merge(_done, on="order_id", how="inner")[
        [
            "order_id",
            "line_no",
            "order_date",
            "store_id",
            "customer_id",
            "product_id",
            "channel",
            "quantity",
            "unit_price",
            "discount_pct",
            "net_amount",
        ]
    ].reset_index(drop=True)

    dim_product = (
        products[
            [
                "product_id",
                "sku",
                "product_name",
                "category",
                "subcategory",
                "brand",
                "unit_cost",
                "list_price",
            ]
        ]
        .sort_values("product_id")
        .reset_index(drop=True)
    )
    dim_product.insert(0, "product_key", range(1, len(dim_product) + 1))

    dim_store = (
        stores[["store_id", "store_name", "store_type", "city", "state", "region"]]
        .sort_values("store_id")
        .reset_index(drop=True)
    )
    print(
        f"fact_sales: {fact_sales.shape}, dim_product: {dim_product.shape}, dim_store: {dim_store.shape}"
    )
    fact_sales.head(5)
    return dim_product, dim_store, fact_sales


@app.cell
def _(mo):
    mo.md(r"""
    ## 3 · Building a date table (`dim_date`)

    Time intelligence in Power BI (`TOTALYTD`, `SAMEPERIODLASTYEAR`, `DATESINPERIOD`) requires a
    **dedicated date table** with **every single calendar day** from start to end — no gaps.

    Many companies also use a **fiscal year** that does not start in January (for example, October
    or July). Pick a fiscal-year start month below to see how `fiscal_year` shifts.
    """)
    return


@app.cell
def _(mo):
    fy_start = mo.ui.dropdown(
        options={"January (calendar)": 1, "July": 7, "October": 10},
        value="October",
        label="Fiscal year starts in",
    )
    fy_start
    return (fy_start,)


@app.cell
def _(fy_start, pd):
    _dates = pd.date_range("2022-01-01", "2025-12-31", freq="D")
    _start_m = fy_start.value
    dim_date = pd.DataFrame(
        {
            "date": _dates,
            "year": _dates.year,
            "month": _dates.month,
            "month_name": _dates.month_name(),
            "quarter": _dates.quarter,
            "iso_week": _dates.isocalendar().week.astype(int).to_numpy(),
            "is_weekend": _dates.day_of_week >= 5,
            "fiscal_year": _dates.year + (_dates.month >= _start_m).astype(int)
            if _start_m > 1
            else _dates.year,
        }
    )
    dim_date[dim_date["date"].between("2025-09-29", "2025-10-03")]
    return (dim_date,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 4 · Exporting the star schema for Power BI

    Exporting to **Parquet** keeps exact column types (dates stay dates, integers stay integers)
    and compresses 5–10× smaller than CSV. Power BI Desktop reads Parquet natively via
    `Get Data → Parquet` (or a folder of Parquet files).

    Below we export all four tables to a temporary directory and print their file sizes.
    """)
    return


@app.cell
def _(Path, dim_date, dim_product, dim_store, fact_sales, tempfile):
    _tables = {
        "fact_sales": fact_sales,
        "dim_product": dim_product,
        "dim_store": dim_store,
        "dim_date": dim_date,
    }
    with tempfile.TemporaryDirectory() as _tmp:
        _out = Path(_tmp)
        for _name, _df in _tables.items():
            _pq = _out / f"{_name}.parquet"
            _csv = _out / f"{_name}.csv"
            _df.to_parquet(_pq, index=False)
            _df.to_csv(_csv, index=False)
            print(
                f"{_name:12s} | parquet: {_pq.stat().st_size / 1024:6.1f} KB "
                f"| csv: {_csv.stat().st_size / 1024:7.1f} KB"
            )
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 5 · Python visuals inside Power BI

    Power BI includes a **Python visual** tile. When you drag columns into its Values well,
    Power BI automatically creates a pandas DataFrame named **`dataset`** (with duplicate rows
    removed!) and runs your script.

    **Constraints to know before using Python visuals:**

    - **Library:** `matplotlib` (and `seaborn`, which renders onto `matplotlib`) only. Plotly and
      Altair interactive HTML widgets do **not** render in a standard Python visual.
    - **Row limit:** 150,000 rows maximum (extra rows are truncated silently).
    - **Timeout:** 5 minutes in Power BI Desktop; 60 seconds in the Power BI Service.
    - **Interactivity:** Python visuals are static PNGs — clicking a bar does **not** cross-filter
      other visuals on the page (though other slicers *do* filter `dataset`).
    - **Deduplication:** Power BI drops duplicate rows before handing you `dataset`. Include a
      unique ID column (like `order_id`) if you need row-level counts.

    Here is a script you could paste directly into a Power BI Python visual, run right here on
    a Harbor `dataset` DataFrame:
    """)
    return


@app.cell
def _(dim_product, fact_sales, plt):
    # In Power BI, Power BI creates `dataset` automatically from the fields you drag in.
    dataset = (
        fact_sales.merge(dim_product[["product_id", "category"]], on="product_id")
        .groupby("category", as_index=False)["net_amount"]
        .sum()
        .sort_values("net_amount")
    )

    _fig, _ax = plt.subplots(figsize=(7, 3.5))
    _ax.barh(dataset["category"], dataset["net_amount"] / 1000, color="#2b6cb0")
    _ax.set_xlabel("Net Sales ($ thousands)")
    _ax.set_title("Harbor Goods — Net Sales by Category (Power BI Python visual style)")
    _ax.spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    _fig
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 6 · DAX vs pandas side by side

    Analysts who move between Power BI and Python often translate the same business logic back
    and forth. Keep this cheat sheet handy:

    | Business question | DAX (Power BI measure) | pandas |
    |---|---|---|
    | Total sales | `SUM(fact_sales[net_amount])` | `fact_sales["net_amount"].sum()` |
    | Filtered total | `CALCULATE(SUM(fact_sales[net_amount]), fact_sales[channel] = "web")` | `fact_sales.loc[fact_sales["channel"] == "web", "net_amount"].sum()` |
    | Distinct customers | `DISTINCTCOUNT(fact_sales[customer_id])` | `fact_sales["customer_id"].nunique()` |
    | Average order value | `DIVIDE([Total Sales], DISTINCTCOUNT(fact_sales[order_id]))` | `fact_sales["net_amount"].sum() / fact_sales["order_id"].nunique()` |
    | Year-to-date sales | `TOTALYTD([Total Sales], dim_date[date])` | `monthly.groupby(monthly.index.year).cumsum()` |
    | Same period last year | `CALCULATE([Total Sales], SAMEPERIODLASTYEAR(dim_date[date]))` | `monthly.shift(12)` |
    | Lookup column | `RELATED(dim_product[category])` | `fact_sales.merge(dim_product[["product_id", "category"]], on="product_id")` |

    **Microsoft Fabric & Semantic Link (`sempy`):** If your team uses Microsoft Fabric, the
    `sempy.fabric` Python library lets a notebook query a published Power BI semantic model
    directly — including evaluating DAX measures (`fabric.evaluate_measure(...)`) so your
    Python models use the exact same governed numbers as the executive dashboard.
    """)
    return


@app.cell
def _(L):
    q = L.quiz(
        "You drag `category` and `net_amount` into a Power BI Python visual, and two orders have the exact same category and amount. What happens in `dataset`?",
        [
            "Both rows appear in `dataset` as expected",
            "Power BI deduplicates rows before passing `dataset`, so one row disappears",
            "Power BI raises a DuplicateKeyError",
        ],
        answer="Power BI deduplicates rows before passing `dataset`, so one row disappears",
        why="Power BI drops duplicate rows when building `dataset`. Always include a unique key (like `order_id` + `line_no`) when row-level counts or sums matter.",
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
                "Building a date table only from dates that appear in `orders`",
                "generate every calendar day with `pd.date_range(start, end, freq='D')` so time intelligence never breaks on quiet days",
            ),
            (
                "Putting Plotly charts in a Power BI Python visual",
                "Python visuals render static `matplotlib` figures only; use Power BI native visuals or custom visuals for interactivity",
            ),
            (
                "Exporting one giant flat table instead of a star schema",
                "split into narrow fact tables and clean dimension tables so Power BI compresses and filters fast",
            ),
            (
                "Forgetting that Power BI deduplicates `dataset` in Python visuals",
                "include a unique key column in the visual's Values well if you aggregate inside Python",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("102.17")
    return


if __name__ == "__main__":
    app.run()
