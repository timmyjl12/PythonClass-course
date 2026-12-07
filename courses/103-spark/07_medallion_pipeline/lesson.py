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
    L.header("103.07")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## The Medallion Architecture

    Real data exports arrive messy: duplicate rows, mixed date formats, dollar signs in numeric columns, and
    inconsistent capitalisation. The **Medallion Architecture** separates cleaning from reporting into three
    clear layers:

    | Layer | Purpose | Example |
    |---|---|---|
    | **Bronze** | Raw data landed **as-is** (append-only, full history, strings intact) | `bronze_orders` |
    | **Silver** | Cleaned, typed, deduplicated, and checked against quality rules | `silver_orders`, `silver_products` |
    | **Gold** | Business-ready aggregates for dashboards and ML | `gold_daily_sales` |

    Keeping Bronze untouched means you can fix a cleaning bug in Silver and re-run without ever re-fetching
    the source files.
    """)
    return


@app.cell
def _(L, get_spark, mo, why_unavailable):
    spark = get_spark("lesson-103-07")
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    from pyspark.sql import functions as F

    print("Spark ready:", spark.version)
    return F, spark


@app.cell
def _(mo):
    mo.md(r"""
    ## 1 · Bronze: land raw data as-is

    We read the **raw** variant of Harbor Goods `small` CSVs without `inferSchema` so Spark keeps every
    column as text and never drops a malformed row at ingest time.
    """)
    return


@app.cell
def _(L, data, mo, spark, why_unavailable):
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    bronze_orders = spark.read.csv(
        str(data.path("orders", size="small", variant="raw")), header=True
    )
    bronze_items = spark.read.csv(
        str(data.path("order_items", size="small", variant="raw")), header=True
    )
    bronze_products = spark.read.csv(
        str(data.path("products", size="small", variant="raw")), header=True
    )
    stores = spark.read.parquet(str(data.path("stores", size="small", fmt="parquet")))
    print(f"bronze_orders:   {bronze_orders.count():,} rows")
    print(f"bronze_items:    {bronze_items.count():,} rows")
    print(f"bronze_products: {bronze_products.count():,} rows")
    return bronze_items, bronze_orders, bronze_products, stores


@app.cell
def _(mo):
    mo.md(r"""
    ## 2 · Silver: clean, type, and deduplicate

    In Silver we fix known raw-export issues:
    - Parse `order_date` across three formats (`yyyy-MM-dd`, `MM/dd/yyyy`, `dd-MMM-yyyy`).
    - Strip `$` and `,` from `order_total` and cast numeric columns to `double`.
    - Deduplicate on primary keys (`order_id`, `product_id`).
    - Standardise `products.category` with `trim` + `initcap`.
    """)
    return


@app.cell
def _(F, L, bronze_items, bronze_orders, bronze_products, mo, spark, why_unavailable):
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    silver_orders = (
        bronze_orders.withColumn(
            "order_date",
            F.coalesce(
                F.expr("try_to_date(CAST(order_date AS STRING), 'yyyy-MM-dd')"),
                F.expr("try_to_date(CAST(order_date AS STRING), 'MM/dd/yyyy')"),
                F.expr("try_to_date(CAST(order_date AS STRING), 'dd-MMM-yyyy')"),
            ),
        )
        .withColumn(
            "order_total",
            F.regexp_replace(F.col("order_total").cast("string"), r"[$,\s]", "").cast("double"),
        )
        .withColumn("net_sales", F.col("net_sales").cast("double"))
        .filter(F.col("order_id").isNotNull() & F.col("order_date").isNotNull())
        .dropDuplicates(["order_id"])
    )
    silver_products = (
        bronze_products.withColumn("category", F.initcap(F.trim(F.col("category"))))
        .withColumn("unit_cost", F.col("unit_cost").cast("double"))
        .withColumn("list_price", F.col("list_price").cast("double"))
        .dropDuplicates(["product_id"])
    )
    silver_items = (
        bronze_items.withColumn("quantity", F.col("quantity").cast("int"))
        .withColumn("net_amount", F.col("net_amount").cast("double"))
        .filter(F.col("quantity") > 0)
    )
    print(f"silver_orders:   {silver_orders.count():,} rows (deduped)")
    print(f"silver_products: {silver_products.count():,} rows")
    print(f"silver_items:    {silver_items.count():,} rows (quantity > 0)")
    return silver_items, silver_orders, silver_products


@app.cell
def _(mo):
    mo.md(r"""
    ## 3 · Data-quality expectations

    An **expectation** is a named SQL boolean rule checked on a table. You can **warn** (log failures),
    **drop** failing rows, or **fail** the pipeline if critical rules break.
    """)
    return


@app.cell
def _(F, L, mo, silver_orders, spark, why_unavailable):
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    _rules = {
        "valid_order_date": "order_date IS NOT NULL",
        "non_negative_total": "order_total >= 0",
        "known_status": "status IN ('completed', 'cancelled', 'returned', 'pending')",
    }
    _total = silver_orders.count()
    for _name, _expr in _rules.items():
        _passed = silver_orders.filter(F.expr(_expr)).count()
        _failed = _total - _passed
        print(f"{_name:20s} passed={_passed:,}  failed={_failed:,}  ok={_failed == 0}")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 4 · Gold: daily sales by region and category (idempotent write)

    An **idempotent** write produces the exact same result if you run the job twice. Using
    `.mode("overwrite")` (or `MERGE` in Delta) prevents duplicate rows on retries.
    """)
    return


@app.cell
def _(
    F,
    L,
    Path,
    mo,
    silver_items,
    silver_orders,
    silver_products,
    spark,
    stores,
    tempfile,
    why_unavailable,
):
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    gold_daily_sales = (
        silver_orders.filter(F.col("status") == "completed")
        .select("order_id", "order_date", "store_id")
        .join(silver_items.select("order_id", "product_id", "net_amount"), on="order_id")
        .join(silver_products.select("product_id", "category"), on="product_id")
        .join(stores.select("store_id", "region"), on="store_id")
        .groupBy("order_date", "region", "category")
        .agg(
            F.countDistinct("order_id").alias("order_count"),
            F.round(F.sum("net_amount"), 2).alias("total_sales"),
        )
        .orderBy("order_date", "region", "category")
    )
    with tempfile.TemporaryDirectory() as _tmp:
        _out = Path(_tmp) / "gold_daily_sales"
        gold_daily_sales.write.mode("overwrite").parquet(str(_out))
        _first_run = spark.read.parquet(str(_out)).count()
        gold_daily_sales.write.mode("overwrite").parquet(str(_out))
        _second_run = spark.read.parquet(str(_out)).count()
        print(f"Gold rows after run 1: {_first_run:,} | after run 2: {_second_run:,}")
    gold_daily_sales.show(5)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 5 · Lakeflow Declarative Pipelines (formerly DLT) syntax

    On Databricks, you can declare the exact same Bronze → Silver → Gold graph with **Lakeflow Spark
    Declarative Pipelines** (`from pyspark import pipelines as dp`, formerly `@dlt.table`). Databricks
    manages the dependency order, retries, and expectation metrics for you:

    ```python
    from pyspark import pipelines as dp
    from pyspark.sql import functions as F

    @dp.table(comment="Raw orders landed as-is")
    def bronze_orders():
        return spark.read.csv("/Volumes/harbor/raw/orders", header=True)

    @dp.table(comment="Cleaned, deduplicated orders")
    @dp.expect_or_drop("valid_order_date", "order_date IS NOT NULL")
    def silver_orders():
        return (
            spark.read.table("bronze_orders")
            .withColumn("order_date", F.to_date("order_date", "yyyy-MM-dd"))
            .dropDuplicates(["order_id"])
        )

    @dp.materialized_view(comment="Daily completed sales by region and category")
    def gold_daily_sales():
        return spark.read.table("silver_orders").groupBy("order_date").count()
    ```

    Locally, we run the exact same DataFrame transformations in plain PySpark.
    """)
    return


@app.cell
def _(L):
    q = L.quiz(
        "Why should the Bronze layer store raw data as-is without dropping malformed rows?",
        [
            "Because Spark cannot filter rows when reading CSV files",
            "So you can fix a Silver cleaning bug and reprocess from Bronze without re-ingesting the source",
            "Because Gold tables read directly from Bronze",
            "To make Parquet files smaller",
        ],
        answer="So you can fix a Silver cleaning bug and reprocess from Bronze without re-ingesting the source",
        why="Bronze is your replayable archive. Keeping raw rows intact lets you iterate on Silver cleaning rules safely.",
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
                "Using .mode('append') for full-table refreshes",
                "Re-running the job doubles your rows. Use .mode('overwrite') or Delta MERGE for idempotent writes.",
            ),
            (
                "Cleaning data inside Bronze",
                "If a cleaning rule has a bug, you lose the original values. Keep Bronze raw and clean in Silver.",
            ),
            (
                "Treating NULL as passing an expectation",
                "In SQL, NULL > 0 evaluates to NULL (not True). Always count non-True rows as failures.",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("103.07")
    return


if __name__ == "__main__":
    app.run()
