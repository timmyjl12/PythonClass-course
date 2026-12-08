import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import tempfile
    from pathlib import Path

    import marimo as mo

    from pyclass import data
    from pyclass import lesson as L
    from pyclass.spark import get_spark, why_unavailable

    return L, Path, data, get_spark, mo, tempfile, why_unavailable


@app.cell
def _(L):
    L.header("103.06")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Why Spark jobs get slow

    Spark splits data into **partitions** and processes them in parallel. Most slow Spark jobs come from four
    causes:

    1. **Shuffles** — moving rows across the network for joins or `groupBy`.
    2. **Data skew** — one partition holds far more rows than the others, so one task drags out the whole stage.
    3. **Wrong file sizes** — thousands of tiny files (too many partitions) or one giant file (no parallelism).
    4. **Recomputing work** — reading and filtering the same DataFrame over and over without caching.

    In this lesson you will read execution plans, measure partition skew, control output file counts, use
    broadcast joins, and cache safely.
    """)
    return


@app.cell
def _(L, get_spark, mo, why_unavailable):
    spark = get_spark("lesson-103-06")
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    print("Spark version:", spark.version)
    print("AQE enabled:", spark.conf.get("spark.sql.adaptive.enabled"))
    print("Broadcast threshold (bytes):", spark.conf.get("spark.sql.autoBroadcastJoinThreshold"))
    return (spark,)


@app.cell
def _(L, data, mo, spark, why_unavailable):
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    orders = spark.read.parquet(str(data.path("orders", size="small", fmt="parquet")))
    stores = spark.read.parquet(str(data.path("stores", size="small", fmt="parquet")))
    print(f"orders: {orders.count():,} rows, {orders.rdd.getNumPartitions()} partition(s)")
    print(f"stores: {stores.count():,} rows, {stores.rdd.getNumPartitions()} partition(s)")
    return orders, stores


@app.cell
def _(mo):
    mo.md(r"""
    ## 1 · Reading `explain()` plans

    Before tuning anything, ask Spark what it actually plans to run. Call `.explain("formatted")` to see the
    **physical plan** — the exact steps Spark executes. Look for `Exchange` (a shuffle) and
    `BroadcastHashJoin` (a fast small-table join).
    """)
    return


@app.cell
def _(L, mo, orders, spark, why_unavailable):
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    _agg = orders.filter("status = 'completed'").groupBy("channel").count()
    L.explain(_agg, "formatted")  # = _agg.explain("formatted"), with folder paths shortened
    _agg.show()
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 2 · Partitions, `repartition`, `coalesce`, and file sizes

    Every partition writes one output file. On a data lake, aim for files around **128 MB–1 GB** in production
    (never thousands of 10 KB files).

    - `repartition(n)` does a **full shuffle** to spread rows evenly across `n` partitions. Use it to increase
      partitions, rebalance skewed data, or partition by a column (`repartition(n, "region")`).
    - `coalesce(n)` merges existing partitions **without a full shuffle**. Use it to shrink partitions before
      writing.
    """)
    return


@app.cell
def _(L, Path, mo, orders, spark, tempfile, why_unavailable):
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    with tempfile.TemporaryDirectory() as _tmp:
        _dir4 = Path(_tmp) / "four_parts"
        _dir1 = Path(_tmp) / "one_part"
        orders.repartition(4).write.mode("overwrite").parquet(str(_dir4))
        orders.repartition(4).coalesce(1).write.mode("overwrite").parquet(str(_dir1))
        _files4 = list(_dir4.glob("*.parquet"))
        _files1 = list(_dir1.glob("*.parquet"))
        print(f"repartition(4) wrote {len(_files4)} parquet files")
        print(f"coalesce(1)    wrote {len(_files1)} parquet file(s)")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 3 · Spotting data skew

    **Data skew** happens when one key (for example, a guest customer ID or a single online store `S000`)
    accounts for most of the rows. If you partition by that key, one task does almost all the work.

    Use `F.spark_partition_id()` to inspect how many rows land in each partition.
    """)
    return


@app.cell
def _(L, mo, orders, spark, why_unavailable):
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    from pyspark.sql import functions as F

    _by_store = orders.repartition(4, "store_id")
    _counts = (
        _by_store.select(F.spark_partition_id().alias("pid"))
        .groupBy("pid")
        .count()
        .orderBy("pid")
        .collect()
    )
    _sizes = [r["count"] for r in _counts]
    _skew = round(max(_sizes) / max(min(_sizes), 1), 2)
    print("Rows per partition (by store_id):", [(r["pid"], r["count"]) for r in _counts])
    print(f"Skew ratio (max / min): {_skew}x")
    return (F,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 4 · Broadcast joins and AQE

    When you join a large fact table (`orders`) to a small dimension table (`stores`, 12 rows), a regular
    **SortMergeJoin** shuffles both tables. A **BroadcastHashJoin** copies the small table to every executor
    so the large table never shuffles.

    - Spark broadcasts tables smaller than `spark.sql.autoBroadcastJoinThreshold` (10 MB by default).
    - You can also request it explicitly with `F.broadcast(small_df)`.
    - **Adaptive Query Execution (AQE)** (`spark.sql.adaptive.enabled = true`) adjusts plans at runtime:
      coalescing tiny shuffle partitions, switching to broadcast joins, and splitting skewed partitions.
    """)
    return


@app.cell
def _(F, L, mo, orders, spark, stores, why_unavailable):
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    _joined = (
        orders.filter(F.col("status") == "completed")
        .join(F.broadcast(stores.select("store_id", "region")), on="store_id", how="inner")
        .groupBy("region")
        .agg(F.round(F.sum("net_sales"), 2).alias("total_sales"))
        .orderBy(F.col("total_sales").desc())
    )
    _plan = _joined._jdf.queryExecution().executedPlan().toString()
    print("Uses BroadcastHashJoin:", "BroadcastHashJoin" in _plan or "BroadcastExchange" in _plan)
    _joined.show()
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 5 · Caching and `unpersist()`

    Because Spark is lazy, running two actions on the same filtered DataFrame recomputes it from disk twice.
    Calling `.cache()` keeps the DataFrame in memory after the first action. Always call `.unpersist()` when
    you are done so you do not starve later stages of memory.
    """)
    return


@app.cell
def _(F, L, mo, orders, spark, why_unavailable):
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    _completed = orders.filter(F.col("status") == "completed").cache()
    _count = _completed.count()  # materializes the cache
    _total = _completed.agg(F.round(F.sum("net_sales"), 2)).first()[0]
    _completed.unpersist()
    print(f"Cached completed orders: {_count:,} rows, net_sales = ${_total:,.2f}")
    return


@app.cell
def _(L):
    q = L.quiz(
        "You have a DataFrame with 64 partitions and want to write 4 Parquet files with minimal shuffle cost. Which method should you call?",
        [
            "df.repartition(4)",
            "df.coalesce(4)",
            "df.cache()",
            "F.broadcast(df)",
        ],
        answer="df.coalesce(4)",
        why="coalesce(4) merges existing partitions without a full network shuffle. repartition(4) shuffles all rows.",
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
                "Calling .cache() on every DataFrame",
                "Only cache DataFrames reused by multiple actions, and always call .unpersist() afterward.",
            ),
            (
                "Broadcasting a large table",
                "Broadcast joins copy the whole table to the driver and every executor; broadcasting a big table causes OutOfMemory errors.",
            ),
            (
                "Using repartition(1) on huge tables",
                "A single partition forces all data onto one executor. Use coalesce() for modest reductions or target ~128 MB per file.",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("103.06")
    return


if __name__ == "__main__":
    app.run()
