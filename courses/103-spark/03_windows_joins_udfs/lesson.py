import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo

    from pyclass import data
    from pyclass import lesson as L
    from pyclass.spark import get_spark, why_unavailable

    return L, data, get_spark, mo, why_unavailable


@app.cell
def _(L):
    L.header("103.03")
    return


@app.cell
def _(L, get_spark, mo, why_unavailable):
    spark = get_spark("103-03-windows-joins-udfs")
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    print("Spark ready:", spark.version)
    return (spark,)


@app.cell
def _(L, data, mo, spark, why_unavailable):
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    from pyspark.sql import functions as F

    orders = spark.read.parquet(str(data.path("orders", size="small", fmt="parquet")))
    stores = spark.read.parquet(str(data.path("stores", size="small", fmt="parquet")))
    completed = orders.filter(F.col("status") == "completed")
    print(f"Completed orders: {completed.count():,}, stores: {stores.count()}")
    return F, completed, stores


@app.cell
def _(mo):
    mo.md(r"""
    ## 1 · Window functions: rank, running total, lag

    A **window function** computes a value for every row using a group of related rows—without collapsing the
    table the way `groupBy` does. You define a window with `Window.partitionBy(...).orderBy(...)`.

    Common uses:
    - **Top-N per group** with `F.row_number().over(w)` or `F.dense_rank().over(w)`
    - **Running totals** with `F.sum('net_sales').over(w)`
    - **Previous value** with `F.lag('net_sales', 1).over(w)`
    """)
    return


@app.cell
def _(F, L, completed, mo, spark, why_unavailable):
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    from pyspark.sql.window import Window

    _w_top = Window.partitionBy("channel").orderBy(F.desc("net_sales"), "order_id")
    _top2 = (
        completed.select("order_id", "channel", "net_sales")
        .withColumn("rank", F.row_number().over(_w_top))
        .filter(F.col("rank") <= 2)
        .orderBy("channel", "rank")
    )
    print("Top 2 orders per channel:")
    _top2.show()
    return (Window,)


@app.cell
def _(mo):
    mo.md(r"""
    `row_number()` assigns a distinct position even for tied sales. Use an order ID as a tie-breaker.
    For a running total, group to one row per channel and date first, then sum from the first day to the current
    row. `lag` gets the previous **observed** day; it does not fill in days with no sales.
    """)
    return


@app.cell
def _(F, L, Window, completed, mo, spark, why_unavailable):
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    _daily = completed.groupBy("channel", "order_date").agg(
        F.round(F.sum("net_sales"), 2).alias("daily_sales")
    )
    _days = Window.partitionBy("channel").orderBy("order_date")
    _through_today = _days.rowsBetween(Window.unboundedPreceding, Window.currentRow)
    _trend = (
        _daily.withColumn("running_total", F.round(F.sum("daily_sales").over(_through_today), 2))
        .withColumn("prev_day", F.lag("daily_sales", 1).over(_days))
        .orderBy("channel", "order_date")
    )
    print("Running total and previous day (first 8 rows):")
    _trend.show(8)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 2 · Join types & broadcast joins

    Joining two large tables forces Spark to **shuffle** data across the cluster so matching keys land on the
    same executor. When one table is small (like `stores`, with 12 rows), wrap it in `F.broadcast(stores)`.
    Spark sends a copy of the small table to every executor and avoids shuffling the big table.

    Useful join types:
    - `inner`: rows present in both tables
    - `left`: all left rows, nulls where the right has no match
    - `left_semi`: left rows that have a match (keeps only left columns)
    - `left_anti`: left rows that have **no** match (great for finding orphans)
    """)
    return


@app.cell
def _(F, L, completed, mo, spark, stores, why_unavailable):
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    _enriched = completed.join(F.broadcast(stores.select("store_id", "region")), "store_id", "left")
    _by_region = (
        _enriched.groupBy("region")
        .agg(F.count("*").alias("orders"), F.round(F.sum("net_sales"), 2).alias("total_sales"))
        .orderBy(F.desc("total_sales"))
    )
    _by_region.show()
    print("Physical plan (look for BroadcastHashJoin):")
    L.explain(_enriched)  # = _enriched.explain(), with folder paths shortened
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 3 · Built-in functions vs `pandas_udf` vs Python `@udf`

    A **user-defined function (UDF)** lets you use Python logic when Spark does not have the operation you need.

    1. **Built-in expressions** run in Spark's Java virtual machine (JVM), where Catalyst can optimize them.
    2. **`@pandas_udf`** exchanges batches of values with pandas using Arrow, a column-oriented memory format.
    3. **Plain `@udf`** calls your Python function once for each row, even when Spark batches the transfer.

    Let's compare the same calculation with all three. For real code, use the built-in expression.
    A pandas UDF batch is **not** the whole table: a mean computed inside it is not a global mean.
    """)
    return


@app.cell
def _(F, L, completed, mo, spark, why_unavailable):
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    import pandas as pd
    from pyspark.sql.functions import pandas_udf, udf
    from pyspark.sql.types import DoubleType

    @pandas_udf(DoubleType())
    def _double_value(s: pd.Series) -> pd.Series:
        return s * 2.0

    @udf(DoubleType())
    def _double_scalar(value):
        return None if value is None else value * 2.0

    _sample = completed.select("order_id", "net_sales").orderBy("order_id").limit(5)
    _sales = F.col("net_sales")
    _sample.select(
        "order_id",
        "net_sales",
        (_sales * 2.0).alias("built_in"),
        _double_value(_sales).alias("pandas_udf"),
        _double_scalar(_sales).alias("python_udf"),
    ).show()
    return


@app.cell
def _(mo):
    mo.md(r"""
    A **z-score** is `(value - mean) / standard deviation`. A score of `0` means the value is at the mean.
    To compute it for the whole table, collect just the two summary values, then apply them with a built-in
    expression. When all values are equal, use `0.0` rather than dividing by zero.
    """)
    return


@app.cell
def _(F, L, completed, mo, spark, why_unavailable):
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    _stats = completed.agg(
        F.mean("net_sales").alias("m"),
        F.stddev_pop("net_sales").alias("s"),
    ).collect()[0]
    _builtin = completed.select(
        "order_id",
        "net_sales",
        F.round((F.col("net_sales") - F.lit(_stats["m"])) / F.lit(_stats["s"]), 3).alias("z_score"),
    )
    print("Built-in z-score (first 5 rows):")
    _builtin.show(5)
    return


@app.cell
def _(L):
    q = L.quiz(
        "Which approach is fastest in PySpark when computing a new column?",
        [
            "A plain Python @udf",
            "Built-in pyspark.sql.functions",
            "Collecting to pandas and recreating the DataFrame",
        ],
        answer="Built-in pyspark.sql.functions",
        why="Built-in functions stay inside the JVM and get full Catalyst optimization, avoiding Python serialization overhead.",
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
                "Using a Python @udf for simple math or string ops",
                "Check `pyspark.sql.functions` first. Built-ins avoid the cost of transferring rows to Python.",
            ),
            (
                "Broadcasting a huge table",
                "Only broadcast small lookup tables (tens of MB). Broadcasting a large table causes driver/executor OOM errors.",
            ),
            (
                "Forgetting partitionBy in a Window",
                "Window.orderBy(...) without partitionBy moves all data into a single partition!",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("103.03")
    return


if __name__ == "__main__":
    app.run()
