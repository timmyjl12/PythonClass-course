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
    L.header("103.01")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Why Spark?

    **pandas** and **Polars** run on one machine. That is fast and simple for megabytes or a few gigabytes of data.
    When a dataset grows to hundreds of gigabytes or terabytes — or when you need to process daily logs across a
    cluster of machines — a single machine runs out of memory.

    **Apache Spark** is a distributed compute engine. You write familiar table operations (filter, join, groupBy),
    and Spark splits the work across many machines automatically.

    ### Driver and executors

    Every Spark job has two roles:

    - **Driver**: your Python process. It builds the query plan and sends tasks out.
    - **Executors**: worker processes (on the same laptop in local mode, or across a cluster in Databricks) that
      actually read files and crunch rows.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Where to run Spark

    Spark runs on the Java Virtual Machine (JVM) and uses Hadoop libraries for file I/O. On **native Windows**,
    Spark can read files, but it **cannot write files** without Hadoop's `winutils.exe`. Pick one of these three
    environments for Track 103:

    | Environment | Best for | How to start |
    |---|---|---|
    | **WSL2 (Ubuntu)** | Fast local work on Windows | Install Java 17 + `uv sync --inexact --group spark` inside WSL2 |
    | **Docker** | Zero-setup, identical to CI | `uv run course docker start 103.01` |
    | **Databricks Free Edition** | Cloud notebooks + Unity Catalog | Upload or copy the code into a free workspace |

    On macOS or Linux, Spark works directly once Java 17 is installed.
    """)
    return


@app.cell
def _(L, get_spark, mo, why_unavailable):
    spark = get_spark("103-01-quickstart")
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    print(f"Spark {spark.version} ready (master: {spark.sparkContext.master})")
    return (spark,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 1 · Reading Harbor orders

    In Track 102 you loaded files with `data.load(...)` into pandas. In Spark, pass the file path from
    `data.path(table, size="small", fmt="parquet")` to `spark.read.parquet(...)`.

    Parquet is Spark's favorite format: it stores column types in the file header, compresses well, and lets Spark
    skip columns it does not need.
    """)
    return


@app.cell
def _(L, data, mo, spark, why_unavailable):
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    orders_path = data.path("orders", size="small", fmt="parquet")
    orders = spark.read.parquet(str(orders_path))
    orders.printSchema()
    return (orders,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 2 · Lazy evaluation: transformations vs actions

    Spark is **lazy**. When you call `filter`, `select`, `withColumn`, or `groupBy`, Spark does **not** touch the
    data yet. It only records the step in a logical plan. These are called **transformations**.

    Nothing runs until you call an **action** — something that needs a concrete answer, such as `show()`, `count()`,
    `collect()`, or `write`.

    Why? Because seeing the whole recipe first lets Spark's **Catalyst optimizer** reorder filters, drop unused
    columns, and combine steps before reading a single byte.
    """)
    return


@app.cell
def _(L, mo, orders, spark, why_unavailable):
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    from pyspark.sql import functions as F

    # Transformations — instant, no data read yet
    completed = orders.filter(F.col("status") == "completed")
    by_channel = (
        completed.groupBy("channel")
        .agg(
            F.count("*").alias("order_count"),
            F.round(F.sum("net_sales"), 2).alias("total_sales"),
            F.round(F.avg("net_sales"), 2).alias("avg_order"),
        )
        .orderBy(F.desc("total_sales"))
    )

    # Action — triggers execution
    by_channel.show()
    return F, by_channel, completed


@app.cell
def _(mo):
    mo.md(r"""
    ## 3 · Adding columns with `withColumn`

    Spark DataFrames are **immutable**. You never modify a column in place; instead, `withColumn` returns a new
    DataFrame with the added or replaced column.
    """)
    return


@app.cell
def _(F, L, completed, mo, spark, why_unavailable):
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    with_tier = completed.withColumn(
        "order_tier",
        F.when(F.col("order_total") >= 200, "high")
        .when(F.col("order_total") >= 50, "medium")
        .otherwise("low"),
    )
    with_tier.groupBy("order_tier").count().orderBy(F.desc("count")).show()
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 4 · Reading the query plan with `explain()`

    Call `.explain()` on any DataFrame to see how Spark will execute it. Read the physical plan **from bottom to
    top**: file scan at the bottom, filters pushed down into the scan, then partial and final aggregations.
    """)
    return


@app.cell
def _(L, by_channel, mo, spark, why_unavailable):
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    L.explain(
        by_channel
    )  # same as by_channel.explain(), with this computer's folder paths shortened
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 5 · Writing output to Parquet

    Always write to a temporary directory during local experiments so you never pollute the repository. In
    production (or Databricks), you write to cloud object storage or a managed Delta table.
    """)
    return


@app.cell
def _(L, by_channel, mo, spark, why_unavailable):
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    import tempfile
    from pathlib import Path

    with tempfile.TemporaryDirectory() as _tmp:
        _out = Path(_tmp) / "channel_summary"
        by_channel.write.mode("overwrite").parquet(str(_out))
        _reloaded = spark.read.parquet(str(_out))
        print(f"Wrote and reloaded {_reloaded.count()} rows from {_out.name}")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 6 · The Spark UI

    In production and on Databricks, every SparkSession exposes a **Spark UI** (usually on port 4040 locally, or
    linked directly from the cluster page in Databricks). It shows stages, tasks, shuffle sizes, and SQL query
    graphs. Our local `get_spark()` disables the UI so headless lessons start fast, but you will rely on it
    whenever you tune real cluster jobs.
    """)
    return


@app.cell
def _(L):
    q = L.quiz(
        "Which of these calls is an **action** that triggers Spark to actually read data?",
        [
            "df.filter(F.col('status') == 'completed')",
            "df.groupBy('channel').agg(F.sum('net_sales'))",
            "df.count()",
            "df.withColumn('tax', F.col('net_sales') * 0.08)",
        ],
        answer="df.count()",
        why="`filter`, `groupBy`, and `withColumn` are lazy transformations. `count()` is an action that executes the plan and returns an integer to the driver.",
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
                "Calling `.collect()` on a huge DataFrame",
                "It pulls every row into the driver's memory and crashes with OutOfMemoryError. Use `.show(20)` or `.limit(n).collect()`.",
            ),
            (
                "Expecting `df.filter(...)` to mutate `df` in place",
                "Spark DataFrames are immutable. Always assign the result: `df = df.filter(...)`.",
            ),
            (
                "Trying to write Parquet/Delta on native Windows",
                "Use WSL2, `uv run course docker start 103.01`, or Databricks Free Edition.",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("103.01")
    return


if __name__ == "__main__":
    app.run()
