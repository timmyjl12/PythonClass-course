import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import logging
    import sqlite3

    import duckdb
    import marimo as mo
    import pandas as pd

    from pyclass import data
    from pyclass import lesson as L

    return L, data, duckdb, logging, mo, pd, sqlite3


@app.cell
def _(L):
    L.header("102.05")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Two embedded SQL engines in Python

    You do not need a database server to run SQL. Python ships with **SQLite** (`sqlite3`) in the
    standard library, and **DuckDB** installs as a single package.

    | Engine | Built for | Killer feature |
    |---|---|---|
    | **SQLite** | Row-oriented OLTP, app state, small local DBs | Zero dependencies, single `.sqlite` file |
    | **DuckDB** | Columnar analytics (OLAP) | Queries Parquet files and pandas DataFrames directly |
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 1 · Connect to the Harbor Goods SQLite database

    `data.path("orders", size="small", fmt="sqlite")` gives us a ready-to-query SQLite database
    containing all Harbor Goods tables.
    """)
    return


@app.cell
def _(data, pd, sqlite3):
    sqlite_path = data.path("orders", size="small", fmt="sqlite")
    with sqlite3.connect(sqlite_path) as _con:
        tables_df = pd.read_sql_query(
            "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name", _con
        )
    print("SQLite file:", sqlite_path.name)
    tables_df
    return (sqlite_path,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 2 · JOIN, GROUP BY, ORDER BY, LIMIT & `pd.read_sql_query`

    Use `pd.read_sql_query(sql, con)` to pull query results straight into a DataFrame.
    """)
    return


@app.cell
def _(pd, sqlite3, sqlite_path):
    _sql = """
    SELECT
        s.region,
        COUNT(*) AS orders,
        ROUND(SUM(o.net_sales), 2) AS net_sales
    FROM orders AS o
    JOIN stores AS s ON o.store_id = s.store_id
    WHERE o.status = 'completed'
    GROUP BY s.region
    ORDER BY net_sales DESC
    LIMIT 5
    """
    with sqlite3.connect(sqlite_path) as _con:
        region_df = pd.read_sql_query(_sql, _con)
    region_df
    return (region_df,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 3 · CTEs and window functions

    A **Common Table Expression (`WITH ... AS (...)`)** breaks a complex query into readable steps.
    A **window function (`RANK() OVER (PARTITION BY ... ORDER BY ...)`)** ranks rows *within* each
    group without collapsing the rows.
    """)
    return


@app.cell
def _(pd, sqlite3, sqlite_path):
    _sql = """
    WITH product_sales AS (
        SELECT
            p.category,
            p.product_name,
            ROUND(SUM(oi.net_amount), 2) AS total_sales
        FROM order_items AS oi
        JOIN products AS p ON oi.product_id = p.product_id
        GROUP BY p.category, p.product_name
    )
    SELECT
        category,
        product_name,
        total_sales,
        RANK() OVER (PARTITION BY category ORDER BY total_sales DESC) AS sales_rank
    FROM product_sales
    WHERE category = 'Outdoor'
    ORDER BY sales_rank
    LIMIT 5
    """
    with sqlite3.connect(sqlite_path) as _con:
        top_outdoor = pd.read_sql_query(_sql, _con)
    top_outdoor
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 4 · Parameterised queries & SQL injection

    **Never** build SQL with f-strings (`f"WHERE customer_id = '{cid}'"`). A malicious input like
    `"' OR '1'='1"` turns your filter into `WHERE customer_id = '' OR '1'='1'` and returns every
    row in the table. Always pass values via `?` placeholders and `params=(...)`.
    """)
    return


@app.cell
def _(pd, sqlite3, sqlite_path):
    _attack = "' OR '1'='1"
    with sqlite3.connect(sqlite_path) as _con:
        _safe = pd.read_sql_query(
            "SELECT order_id, customer_id, net_sales FROM orders WHERE customer_id = ?",
            _con,
            params=(_attack,),
        )
    print(f"Parameterised query with attack payload returned {len(_safe)} rows (safe!).")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 5 · DuckDB: query Parquet files & DataFrames directly

    DuckDB reads Parquet files straight from disk without loading them into pandas first, and it
    can also query any local pandas DataFrame by variable name.
    """)
    return


@app.cell
def _(data, duckdb, region_df):
    _pq = data.path("orders", size="small", fmt="parquet")
    _duck_con = duckdb.connect()
    try:
        _monthly = _duck_con.execute(
            """
            SELECT
                strftime(CAST(order_date AS DATE), '%Y-%m') AS month,
                ROUND(SUM(net_sales), 2) AS net_sales
            FROM read_parquet(?)
            WHERE status = 'completed'
            GROUP BY month
            ORDER BY month DESC
            LIMIT 6
            """,
            [str(_pq)],
        ).df()
        _from_df = _duck_con.execute(
            "SELECT region, net_sales FROM region_df WHERE net_sales > 0 ORDER BY net_sales DESC"
        ).df()
    finally:
        _duck_con.close()
    print("DuckDB queried DataFrame rows:", len(_from_df))
    _monthly
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 6 · Logging SQL queries

    In production scripts, log the SQL template and parameter count (never secrets) using Python's
    `logging` module — or SQLite's `set_trace_callback` — so slow or failing queries are easy to
    debug.
    """)
    return


@app.cell
def _(logging, sqlite3, sqlite_path):
    _logger = logging.getLogger("pyclass.sql_demo")
    _logged: list[str] = []
    with sqlite3.connect(sqlite_path) as _con:
        _con.set_trace_callback(_logged.append)
        _count = _con.execute(
            "SELECT COUNT(*) FROM orders WHERE status = ?", ("completed",)
        ).fetchone()[0]
    _logger.info("Completed orders: %s", _count)
    print("Completed orders:", _count)
    print("Traced SQL:", _logged[-1])
    return


@app.cell
def _(mo, region_df):
    region_picker = mo.ui.dropdown(
        options=region_df["region"].tolist(),
        value=region_df["region"].iloc[0],
        label="Filter orders by region:",
    )
    region_picker
    return (region_picker,)


@app.cell
def _(pd, region_picker, sqlite3, sqlite_path):
    with sqlite3.connect(sqlite_path) as _con:
        _rows = pd.read_sql_query(
            """
            SELECT o.order_id, o.order_date, o.channel, o.net_sales
            FROM orders AS o
            JOIN stores AS s ON o.store_id = s.store_id
            WHERE s.region = ? AND o.status = 'completed'
            ORDER BY o.net_sales DESC
            LIMIT 5
            """,
            _con,
            params=(region_picker.value,),
        )
    _rows
    return


@app.cell
def _(L):
    q = L.quiz(
        "When should you reach for DuckDB instead of SQLite?",
        [
            "When you need to run analytical aggregations directly over Parquet files or large DataFrames",
            "When you need a zero-dependency standard-library module with no pip installs",
            "When you need to prevent SQL injection",
        ],
        answer="When you need to run analytical aggregations directly over Parquet files or large DataFrames",
        why="DuckDB is a columnar OLAP engine built for fast analytics on Parquet/CSV/DataFrames; SQLite is great for lightweight row-oriented storage.",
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
                "Using f-strings to put variables into SQL",
                "Always use `?` placeholders with `params=(val,)` to prevent SQL injection and quoting bugs.",
            ),
            (
                "Passing `(val)` instead of `(val,)` for a single SQL parameter",
                "In Python, `('C001')` is a string, not a 1-tuple. Add the trailing comma: `('C001',)` or use a list `['C001']`.",
            ),
            (
                "Using `WHERE` on a window function alias",
                "SQL evaluates `WHERE` before window functions. Wrap the window query in a CTE and filter in the outer `SELECT`.",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("102.05")
    return


if __name__ == "__main__":
    app.run()
