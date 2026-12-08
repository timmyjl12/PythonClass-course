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
    L.header("103.02")
    return


@app.cell
def _(L, get_spark, mo, why_unavailable):
    spark = get_spark("103-02-df-sql")
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    print(f"Spark {spark.version} ready")
    return (spark,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 1 · One question, three ways

    PySpark lets you write transformations with the **DataFrame API** (Python methods) or with **Spark SQL**
    (SQL strings). Both go through the same **Catalyst optimizer**. These equivalent queries produce the same
    physical steps, so pick the notation you and your team find clearer.

    Let's answer the same question on Harbor Goods orders three ways:
    *"For completed orders, how many orders and how much `net_sales` came from each channel?"*
    """)
    return


@app.cell
def _(L, data, mo, spark, why_unavailable):
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    from pyspark.sql import functions as F

    orders_path = data.path("orders", size="small", fmt="parquet")
    orders = spark.read.parquet(str(orders_path))
    print(f"Loaded {orders.count():,} orders from {orders_path.name}")
    return F, orders


@app.cell
def _(mo):
    mo.md(r"""
    ### Way 1: DataFrame API
    """)
    return


@app.cell
def _(F, L, mo, orders, spark, why_unavailable):
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    df_summary = (
        orders.filter(F.col("status") == "completed")
        .groupBy("channel")
        .agg(
            F.count("*").alias("orders"),
            F.round(F.sum("net_sales"), 2).alias("net_sales"),
        )
        .orderBy(F.desc("net_sales"))
    )
    df_summary.show()
    return (df_summary,)


@app.cell
def _(mo):
    mo.md(r"""
    ### Way 2: Spark SQL on a temporary view

    `createOrReplaceTempView("orders")` registers the DataFrame under a name for this session only.
    No data is copied or written to disk.
    """)
    return


@app.cell
def _(L, mo, orders, spark, why_unavailable):
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    orders.createOrReplaceTempView("orders")
    sql_summary = spark.sql(
        """
        SELECT
            channel,
            COUNT(*) AS orders,
            ROUND(SUM(net_sales), 2) AS net_sales
        FROM orders
        WHERE status = 'completed'
        GROUP BY channel
        ORDER BY net_sales DESC
        """
    )
    sql_summary.show()
    return (sql_summary,)


@app.cell
def _(mo):
    mo.md(r"""
    ### Way 3: pandas comparison

    For small tables that fit in memory, you can also answer this question in pandas. Read the same Parquet file
    and compare its output to the two Spark results.
    """)
    return


@app.cell
def _(data):
    import pandas as _pd

    _pdf = _pd.read_parquet(data.path("orders", size="small", fmt="parquet"))
    _completed = _pdf[_pdf["status"] == "completed"]
    _pd_summary = (
        _completed.groupby("channel", as_index=False)
        .agg(orders=("order_id", "count"), net_sales=("net_sales", "sum"))
        .sort_values("net_sales", ascending=False)
    )
    _pd_summary["net_sales"] = _pd_summary["net_sales"].round(2)
    print(_pd_summary.to_string(index=False))
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 2 · Same physical plan

    Let's compare `.explain()` for the DataFrame API and Spark SQL queries. Catalyst optimizes both into the
    same sequence of scan → filter → hash aggregate → sort.
    """)
    return


@app.cell
def _(L, df_summary, mo, spark, sql_summary, why_unavailable):
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    print("--- DataFrame API plan ---")
    L.explain(df_summary)  # = df_summary.explain(), with folder paths shortened
    print("--- Spark SQL plan ---")
    L.explain(sql_summary)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 3 · Schemas and `StructType`

    Parquet files store their schema in the file footer, so Spark knows every column's type immediately.
    CSV and JSON files do **not** store types. If you pass `inferSchema=True`, Spark has to read the file
    *twice* (once to guess types, once to load) — and it can still guess wrong (for example, turning zip codes
    into integers and dropping leading zeros).

    In production, define an explicit **`StructType`** schema.
    """)
    return


@app.cell
def _(L, mo, spark, why_unavailable):
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    from pyspark.sql.types import DoubleType, StringType, StructField, StructType

    order_schema = StructType(
        [
            StructField("order_id", StringType(), nullable=False),
            StructField("customer_id", StringType(), nullable=True),
            StructField("channel", StringType(), nullable=True),
            StructField("net_sales", DoubleType(), nullable=True),
        ]
    )
    print(order_schema.simpleString())
    return (order_schema,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 4 · Schema enforcement on read

    When you pass `.schema(order_schema)` to `spark.read.csv(...)`, you also choose what happens to a malformed
    row (for instance, text in a numeric column):

    - `PERMISSIVE` (default): sets bad fields to `null` and keeps the row.
    - `DROPMALFORMED`: silently drops rows that do not match the schema.
    - `FAILFAST`: raises an error if Spark encounters a bad row while reading data.

    These modes govern parsing, not all business rules. For example, check for missing order IDs separately:
    setting `nullable=False` in your schema does not enforce non-null CSV values.
    """)
    return


@app.cell
def _(L, Path, mo, order_schema, spark, tempfile, why_unavailable):
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    with tempfile.TemporaryDirectory() as _tmp:
        _csv = Path(_tmp) / "sample_orders.csv"
        _csv.write_text(
            "order_id,customer_id,channel,net_sales\n"
            "O1,C1,web,49.99\n"
            "O2,C2,store,NOT_A_NUMBER\n"
            "O3,,mobile,120.50\n",
            encoding="utf-8",
        )
        print("PERMISSIVE (keeps row O2 with null net_sales):")
        spark.read.schema(order_schema).option("header", True).option("mode", "PERMISSIVE").csv(
            str(_csv)
        ).show()
        print("DROPMALFORMED (drops row O2):")
        spark.read.schema(order_schema).option("header", True).option("mode", "DROPMALFORMED").csv(
            str(_csv)
        ).show()
    return


@app.cell
def _(L):
    q_df_sql = L.quiz(
        "For the equivalent queries above, which notation changes how Spark executes the query?",
        [
            "DataFrame API, because it skips parsing SQL",
            "Spark SQL, because it runs directly on the JVM",
            "Neither — both compile through Catalyst to the same physical plan",
            "pandas, because Spark always converts to pandas first",
        ],
        answer="Neither — both compile through Catalyst to the same physical plan",
        why="The SQL string and the DataFrame operations describe the same query, so Catalyst chooses the same physical steps here.",
    )
    q_df_sql.ui
    return (q_df_sql,)


@app.cell
def _(q_df_sql):
    q_df_sql.feedback()
    return


@app.cell
def _(L):
    L.mistakes(
        [
            (
                "Using `inferSchema=True` on large CSVs in production",
                "Define an explicit `StructType` schema so Spark reads the file once and never mis-types IDs or zip codes.",
            ),
            (
                "Assuming `createOrReplaceTempView` writes data to disk",
                "A temp view is just a session-scoped name pointing to a lazy DataFrame — nothing is materialized.",
            ),
            (
                "Leaving `mode='PERMISSIVE'` without checking for nulls",
                "Malformed numbers silently become `null`; use `DROPMALFORMED`, `FAILFAST`, or a `_corrupt_record` column.",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("103.02")
    return


if __name__ == "__main__":
    app.run()
