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
    L.header("103.04")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Why Delta Lake?

    Plain Parquet files are great for reading, but hard to maintain in production:

    - You cannot easily update or delete a single row.
    - A failed write can leave half-written files behind.
    - There is no built-in history of what the table looked like yesterday.

    **Delta Lake** is an open storage layer on top of Parquet. It adds a `_delta_log/` transaction log alongside
    your Parquet files. That log makes changes **atomic**: readers see the old version or the new version, not a
    half-written table. Delta provides **ACID transactions**: atomicity, consistency, isolation, and durability.
    """)
    return


@app.cell
def _(L, get_spark, mo, why_unavailable):
    spark = get_spark("103-04-delta", delta=True)
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    spark.conf.set("spark.databricks.delta.snapshotPartitions", "2")
    print("Delta-enabled SparkSession ready:", spark.version)
    return (spark,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 1 · Write and read a Delta table

    Writing a Delta table looks just like Parquet, with `.format("delta")`. Notice the `_delta_log` folder
    created inside the output directory.
    """)
    return


@app.cell
def _(L, Path, data, get_spark, mo, tempfile, why_unavailable):
    # Check the same cached session independently so a stopped Delta cell does not stop this fallback.
    mo.stop(why_unavailable() is not None or get_spark("103-04-delta", delta=True) is not None)
    _delta_skip = L.skipped("Delta could not start. A plain Parquet round trip is shown instead.")
    _plain = get_spark("103-04-parquet-fallback")
    mo.stop(_plain is None, L.skipped(why_unavailable() or "Spark unavailable"))
    _orders = _plain.read.parquet(str(data.path("orders", size="small", fmt="parquet")))
    with tempfile.TemporaryDirectory() as _tmp:
        _path = str(Path(_tmp) / "orders_parquet")
        _orders.select("order_id", "net_sales").limit(3).write.parquet(_path)
        _plain.read.parquet(_path).show()
    _delta_skip
    return


@app.cell
def _(L, Path, data, mo, spark, tempfile, why_unavailable):
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    from delta.tables import DeltaTable
    from pyspark.sql import functions as F

    orders = spark.read.parquet(str(data.path("orders", size="small", fmt="parquet"))).select(
        "order_id", "net_sales"
    )
    delta_temp = tempfile.TemporaryDirectory(prefix="pyclass-delta-")
    _path = str(Path(delta_temp.name) / "orders_delta")
    orders.orderBy("order_id").limit(20).write.format("delta").save(_path)

    target = DeltaTable.forPath(spark, _path)
    print("Directory contents:", sorted(p.name for p in Path(_path).iterdir()))
    target.toDF().orderBy("order_id").show(3)
    return F, delta_temp, orders, target


@app.cell
def _(mo):
    mo.md(r"""
    ## 2 · MERGE (upsert)

    In data engineering, you rarely overwrite an entire table every hour. Instead, you **upsert** (update existing
    rows and insert new ones) with `DeltaTable.merge(...)`.
    """)
    return


@app.cell
def _(F, L, mo, orders, spark, target, why_unavailable):
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    # The first order is in the target; the last order is not.
    _correction = (
        orders.orderBy("order_id")
        .limit(1)
        .withColumn("net_sales", F.round(F.col("net_sales") + 10.0, 2))
    )
    _new_order = orders.orderBy(F.desc("order_id")).limit(1)
    _updates = _correction.unionByName(_new_order)
    (
        target.alias("t")
        .merge(_updates.alias("s"), "t.order_id = s.order_id")
        .whenMatchedUpdateAll()
        .whenNotMatchedInsertAll()
        .execute()
    )
    merged_version = target.history(1).select("version").first()["version"]
    print(f"Updated one order and inserted one order in version {merged_version}.")
    return (merged_version,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 3 · Time travel

    Every write or merge creates a new **version** in `_delta_log/`. You can inspect the history and query any
    previous version with `.option("versionAsOf", 0)`.
    """)
    return


@app.cell
def _(L, Path, delta_temp, merged_version, mo, spark, target, why_unavailable):
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    target.history().select("version", "operation").show()
    table_path = str(Path(delta_temp.name) / "orders_delta")
    for _version in (0, merged_version):
        print(f"Version {_version}, first order:")
        _snapshot = spark.read.format("delta").option("versionAsOf", _version).load(table_path)
        _snapshot.orderBy("order_id").show(1)
    return (table_path,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 4 · Schema enforcement and evolution

    By default, Delta rejects writes that add unexpected columns (**schema enforcement**). When you intentionally
    want to add a column, pass `.option("mergeSchema", "true")`.
    """)
    return


@app.cell
def _(F, L, mo, orders, spark, table_path, why_unavailable):
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    from pyspark.errors import AnalysisException

    # Take a new row from the middle, not an order already in the table.
    _batch = orders.orderBy("order_id").limit(21).orderBy(F.desc("order_id")).limit(1)
    _extra = _batch.withColumn("audit_note", F.lit("new export"))
    try:
        _extra.write.format("delta").mode("append").save(table_path)
    except AnalysisException:
        print("Schema enforcement blocked the unexpected audit_note column.")

    _extra.write.format("delta").mode("append").option("mergeSchema", "true").save(table_path)
    _latest = spark.read.format("delta").load(table_path)
    _latest.orderBy(F.desc_nulls_last("audit_note"), "order_id").show(2)
    evolved_path = table_path
    return (evolved_path,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 5 · Maintenance: `OPTIMIZE`, `ZORDER`, and `VACUUM`

    Over time, many small appends create hundreds of tiny Parquet files. Delta provides maintenance commands:

    - **`OPTIMIZE`** compacts many small files into fewer, larger files.
    - **`ZORDER BY (col)`** puts similar values near each other so filtered queries can skip irrelevant files.
      Open-source Delta supports Z-ordering on compatible versions via `DeltaTable.optimize().executeZOrderBy(...)`.
      Databricks also offers managed optimizations that are not available in this local session.
    - **`VACUUM`** removes unreferenced data files older than the retention period (7 days by default).
      Historical versions that need those files can no longer be read. We do not vacuum this demo.
    """)
    return


@app.cell
def _(L, evolved_path, mo, spark, why_unavailable):
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    from delta.tables import DeltaTable as _DeltaTable

    _DeltaTable.forPath(spark, evolved_path).optimize().executeCompaction().select(
        "metrics.numFilesAdded", "metrics.numFilesRemoved"
    ).show()
    return


@app.cell
def _(L):
    q_delta = L.quiz(
        "Which option lets you append a DataFrame that has a brand-new column to an existing Delta table?",
        [
            "option('overwriteSchema', 'true')",
            "option('mergeSchema', 'true')",
            "option('versionAsOf', 0)",
            "mode('ignore')",
        ],
        answer="option('mergeSchema', 'true')",
        why="`mergeSchema=true` evolves the table schema to include new columns on append.",
    )
    q_delta.ui
    return (q_delta,)


@app.cell
def _(q_delta):
    q_delta.feedback()
    return


@app.cell
def _(L):
    L.mistakes(
        [
            (
                "Forgetting `delta=True` in `get_spark()`",
                "Without the Delta extensions configured, Spark raises `ClassNotFoundException` for format `delta`.",
            ),
            (
                "Running `VACUUM` with 0-hour retention in production",
                "It can delete files still being read by concurrent queries and destroys time-travel history.",
            ),
            (
                "Using `overwriteSchema` when you only wanted to add a column",
                "`overwriteSchema` replaces the entire schema and requires `mode('overwrite')`; use `mergeSchema` for appends.",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("103.04")
    return


if __name__ == "__main__":
    app.run()
