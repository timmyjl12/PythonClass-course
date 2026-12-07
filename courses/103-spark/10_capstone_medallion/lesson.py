import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import tempfile
    from pathlib import Path

    import marimo as mo
    import pandas as pd

    from pyclass import data
    from pyclass import lesson as L
    from pyclass.spark import get_spark, why_unavailable

    return L, Path, data, get_spark, mo, pd, tempfile, why_unavailable


@app.cell
def _(L):
    L.header("103.10")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Capstone: end-to-end medallion pipeline

    In this capstone you combine everything from Track 103 into one reusable pipeline:

    1. **Bronze** — ingest raw Harbor Goods CSVs as-is into Parquet.
    2. **Silver** — parse mixed dates, clean currency strings, standardise categories, filter bad
       quantities, and deduplicate primary keys.
       Invalid lines, including orphan products, go to a **quarantine** table instead of vanishing.
    3. **Gold** — compute daily completed sales by region and category.
    4. **Quality checks** — prove uniqueness, valid dates, positive quantities, and positive sales.
    5. **Reconciliation** — compare the Spark Gold table against an independent pandas calculation.
    """)
    return


@app.cell
def _(L, get_spark, mo, why_unavailable):
    spark = get_spark("lesson-103-10")
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    from pyspark.sql import Window
    from pyspark.sql import functions as F

    print("Spark ready:", spark.version)
    return F, Window, spark


@app.cell
def _(mo):
    mo.md(r"""
    ## 1 · Inspect the raw source folder

    We point the pipeline at Harbor Goods `tiny` raw CSVs (`orders.csv`, `order_items.csv`,
    `products.csv`, `stores.csv`).
    """)
    return


@app.cell
def _(L, data, mo, spark, why_unavailable):
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    raw_dir = data.path("orders", size="tiny", variant="raw", fmt="csv").parent
    for _name in ("orders.csv", "order_items.csv", "products.csv", "stores.csv"):
        _p = raw_dir / _name
        print(f"{_name:16s} exists={_p.exists()}  size={_p.stat().st_size:,} bytes")
    return (raw_dir,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 2 | Bronze: save what arrived

    Every layer writes Parquet in overwrite mode. A rerun replaces the same paths instead of
    appending the same data twice. Write to a temporary lakehouse, not the repository.
    """)
    return


@app.cell
def _(Path, raw_dir, spark, tempfile):
    lakehouse = tempfile.TemporaryDirectory()
    out = Path(lakehouse.name)
    # Bronze: preserve malformed values as strings, including duplicate rows.
    bronze = {}
    for _name in ("orders", "order_items", "products", "stores"):
        bronze[_name] = spark.read.csv(str(raw_dir / f"{_name}.csv"), header=True)
        bronze[_name].write.mode("overwrite").parquet(str(out / "bronze" / _name))
    print("Bronze order rows:", bronze["orders"].count())
    return bronze, lakehouse, out


@app.cell
def _(mo):
    mo.md(r"""
    ## 3 | Silver: parse types before checking values

    Try each known date format and strip currency punctuation. The raw extract has duplicate
    orders, so keep one per order ID. Type the line fields but do not discard invalid lines yet.
    """)
    return


@app.cell
def _(F, bronze):
    orders = (
        bronze["orders"]
        .withColumn(
            "order_date",
            F.coalesce(
                *[
                    F.try_to_date("order_date", fmt)
                    for fmt in ("yyyy-MM-dd", "MM/dd/yyyy", "dd-MMM-yyyy")
                ]
            ),
        )
        .withColumn(
            "order_total", F.regexp_replace("order_total", r"[$,\s]", "").try_cast("double")
        )
        .withColumn("net_sales", F.col("net_sales").try_cast("double"))
        .where(F.col("order_id").isNotNull() & F.col("order_date").isNotNull())
        .dropDuplicates(["order_id"])
    )
    products = (
        bronze["products"]
        .withColumn("category", F.initcap(F.trim("category")))
        .withColumn("unit_cost", F.col("unit_cost").try_cast("double"))
        .withColumn("list_price", F.col("list_price").try_cast("double"))
        .dropDuplicates(["product_id"])
    )
    items = bronze["order_items"].withColumns(
        {
            "line_no": F.col("line_no").try_cast("int"),
            "quantity": F.col("quantity").try_cast("int"),
            "unit_price": F.col("unit_price").try_cast("double"),
            "discount_pct": F.col("discount_pct").try_cast("double"),
            "net_amount": F.col("net_amount").try_cast("double"),
        }
    )
    items.select("order_id", "line_no", "quantity", "net_amount").show(4)
    return items, orders, products


@app.cell
def _(mo):
    mo.md(r"""
    ## 4 | Split accepted and quarantined order lines

    Identify an order line by `(order_id, line_no)`. Use **left joins** so you can see missing
    order, product or store lookups. Quarantine invalid rows with a reason. For a repeated key,
    keep at most one valid row and quarantine the extra copies. Bronze still has the raw values.
    """)
    return


@app.cell
def _(F, Window, bronze, items, lakehouse, orders, out, products):
    _ = lakehouse  # Keep the temporary lakehouse alive across cells.
    # Keep failed lookups visible until every raw line has a disposition.
    _classified = (
        items.join(
            orders.select("order_id", "order_date", "store_id", "status"), "order_id", "left"
        )
        .join(products.select("product_id", "category"), "product_id", "left")
        .join(bronze["stores"].select("store_id", "region"), "store_id", "left")
        .withColumn(
            "reject_reason",
            F.when(F.col("order_id").isNull() | F.col("line_no").isNull(), "invalid_key")
            .when(F.col("quantity").isNull() | (F.col("quantity") <= 0), "invalid_quantity")
            .when(F.col("order_date").isNull(), "unknown_order")
            .when(F.col("category").isNull(), "unknown_product")
            .when(F.col("region").isNull(), "unknown_store")
            .when(F.col("net_amount").isNull(), "invalid_net_amount"),
        )
    )
    # Rank valid lines first. For a repeated key, accept at most one valid line.
    _line_window = Window.partitionBy("order_id", "line_no").orderBy(
        F.col("reject_reason").isNotNull(),
        "product_id",
        "quantity",
        "unit_price",
        "discount_pct",
        "net_amount",
    )
    _classified = _classified.withColumn("line_rank", F.row_number().over(_line_window)).withColumn(
        "reject_reason",
        F.when(
            F.col("reject_reason").isNull() & (F.col("line_rank") > 1), "duplicate_line"
        ).otherwise(F.col("reject_reason")),
    )
    accepted = _classified.where(F.col("reject_reason").isNull())
    _rejected = _classified.where(F.col("reject_reason").isNotNull()).select(
        *items.columns, "reject_reason"
    )
    orders.write.mode("overwrite").parquet(str(out / "silver" / "orders"))
    products.write.mode("overwrite").parquet(str(out / "silver" / "products"))
    accepted.select(*items.columns).write.mode("overwrite").parquet(
        str(out / "silver" / "order_items")
    )
    _rejected.write.mode("overwrite").parquet(str(out / "quarantine" / "order_items"))
    _rejected.groupBy("reject_reason").count().show()
    return (accepted,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 5 | Gold: publish sales and check the stored tables

    Group **accepted completed** lines by date, region and category. Valid lines from cancelled
    orders still belong in Silver but do not contribute sales. Use the recorded `net_amount`;
    the raw variant also has `unit_price` outliers, so do not recompute sales from that column.

    After writing Gold, read the saved tables to check the line-count bridge and data quality.
    """)
    return


@app.cell
def _(F, accepted, out, spark):
    _gold = (
        accepted.where(F.col("status") == "completed")
        .groupBy("order_date", "region", "category")
        .agg(
            F.countDistinct("order_id").alias("order_count"),
            F.round(F.sum("net_amount"), 2).alias("total_sales"),
        )
    )
    _gold.orderBy("order_date", "region", "category").write.mode("overwrite").parquet(
        str(out / "gold" / "daily_sales")
    )
    _orders = spark.read.parquet(str(out / "silver" / "orders"))
    _items = spark.read.parquet(str(out / "silver" / "order_items"))
    _gold = spark.read.parquet(str(out / "gold" / "daily_sales"))
    _order_checks = _orders.agg(
        F.count("*").alias("rows"),
        F.countDistinct("order_id").alias("unique_ids"),
        F.count("order_date").alias("valid_dates"),
    ).first()
    _invalid_qty = F.col("quantity").isNull() | (F.col("quantity") <= 0)
    _gold_checks = _gold.agg(
        F.count("*").alias("rows"),
        F.count_if(F.col("total_sales").isNull() | (F.col("total_sales") <= 0)).alias("bad_sales"),
    ).first()
    _checks = {
        "silver_orders_unique": _order_checks.rows == _order_checks.unique_ids,
        "silver_orders_valid_dates": _order_checks.rows == _order_checks.valid_dates,
        "silver_items_positive_qty": _items.where(_invalid_qty).isEmpty(),
        "gold_non_empty": _gold_checks.rows > 0,
        "gold_positive_sales": _gold_checks.bad_sales == 0,
    }
    _raw_count = spark.read.parquet(str(out / "bronze" / "order_items")).count()
    _accepted_count = _items.count()
    rejected_items = spark.read.parquet(str(out / "quarantine" / "order_items")).count()
    print(
        f"Bronze {_raw_count} = Silver {_accepted_count} + quarantine {rejected_items}:",
        _raw_count == _accepted_count + rejected_items,
    )
    print("Checks on saved tables:", _checks)
    spark_gold_pdf = _gold.toPandas()
    return rejected_items, spark_gold_pdf


@app.cell
def _(mo):
    mo.md(r"""
    ## 6 | Reconcile against pandas reading the raw CSVs

    A reconciliation is a check that two independent calculations agree. Re-read the four
    source CSVs in pandas. Keep the acceptance rules the same but do not use any Spark output
    to calculate the reference. Compare each `(order_date, region, category)` and its values,
    not just the grand total: moving a sale to the wrong day can leave the grand total unchanged.
    """)
    return


@app.cell
def _(pd, raw_dir, rejected_items, spark_gold_pdf):
    _orders = pd.read_csv(raw_dir / "orders.csv")
    _orders["order_date"] = pd.to_datetime(_orders["order_date"], format="mixed", errors="coerce")
    _orders = _orders.dropna(subset=["order_id", "order_date"]).drop_duplicates("order_id")
    _products = pd.read_csv(raw_dir / "products.csv").drop_duplicates("product_id")
    _products["category"] = _products["category"].str.strip().str.title()
    _stores = pd.read_csv(raw_dir / "stores.csv")
    _lines = pd.read_csv(raw_dir / "order_items.csv")
    _linked = (
        _lines.merge(
            _orders[["order_id", "order_date", "store_id", "status"]], on="order_id", how="left"
        )
        .merge(_products[["product_id", "category"]], on="product_id", how="left")
        .merge(_stores[["store_id", "region"]], on="store_id", how="left")
    )
    _valid_lines = (
        _linked.loc[_linked["quantity"].gt(0)]
        .dropna(subset=["order_id", "line_no", "order_date", "category", "region", "net_amount"])
        .sort_values(
            ["product_id", "quantity", "unit_price", "discount_pct", "net_amount"],
            na_position="first",
        )
        .drop_duplicates(["order_id", "line_no"])
    )
    _expected_rejected = len(_lines) - len(_valid_lines)
    _keys = ["order_date", "region", "category"]
    _reference = (
        _valid_lines.loc[_valid_lines["status"].eq("completed")]
        .groupby(_keys, as_index=False)
        .agg(order_count=("order_id", "nunique"), total_sales=("net_amount", "sum"))
        .sort_values(_keys)
        .reset_index(drop=True)
    )
    _reference["total_sales"] = _reference["total_sales"].round(2)
    _actual = spark_gold_pdf.sort_values(_keys).reset_index(drop=True).copy()
    _actual["order_date"] = pd.to_datetime(_actual["order_date"])
    try:
        pd.testing.assert_frame_equal(_actual, _reference, check_dtype=False, atol=0.01, rtol=0)
        print(f"Gold agrees with pandas on all {len(_reference)} keys and values.")
    except AssertionError as _mismatch:
        print(f"Gold did not reconcile: {_mismatch}")
    print(f"Rejected rows: Spark={rejected_items}, pandas={_expected_rejected}.")
    _actual.head()
    return


@app.cell
def _(L):
    q = L.quiz(
        "When reconciling a Spark Gold table against a pandas reference, why do we compare floating-point totals within a small tolerance (e.g., 0.01) instead of exact `==`?",
        [
            "Because Spark drops random rows during groupBy",
            "Because floating-point addition order differs across parallel partitions, causing tiny rounding differences",
            "Because pandas cannot read Parquet files",
            "Because Spark uses integer division for sum()",
        ],
        answer="Because floating-point addition order differs across parallel partitions, causing tiny rounding differences",
        why="Parallel reductions add floats in partition order, so 1e-9 differences are normal; always compare with a tolerance.",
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
                "Forgetting to deduplicate order_items on the composite key (order_id, line_no)",
                "Deduplicating only on order_id would drop all other line items in multi-item orders.",
            ),
            (
                "Comparing Spark and pandas floats with exact equality",
                "Use pytest.approx or abs(a - b) <= 0.01 because parallel sum order differs.",
            ),
            (
                "Using an inner join before counting rejected lines",
                "Use a left join and send lines with missing references to quarantine.",
            ),
            (
                "Skipping quality checks after writing Gold",
                "Always assert uniqueness, non-null keys, and positive totals before publishing a Gold table.",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("103.10")
    return


if __name__ == "__main__":
    app.run()
