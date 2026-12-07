"""Reference solutions for 103.10 — Capstone: end-to-end medallion pipeline."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from pyspark.sql import Window
from pyspark.sql import functions as F


def run_pipeline(spark: Any, raw_dir: str | Path, out_dir: str | Path) -> dict[str, int]:
    raw, out = Path(raw_dir), Path(out_dir)

    # Bronze: preserve malformed values as strings, including duplicate rows.
    bronze = {}
    for name in ("orders", "order_items", "products", "stores"):
        bronze[name] = spark.read.csv(str(raw / f"{name}.csv"), header=True)
        bronze[name].write.mode("overwrite").parquet(str(out / "bronze" / name))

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

    # Keep failed lookups visible until every raw line has a disposition.
    classified = (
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
    line_window = Window.partitionBy("order_id", "line_no").orderBy(
        F.col("reject_reason").isNotNull(),
        "product_id",
        "quantity",
        "unit_price",
        "discount_pct",
        "net_amount",
    )
    classified = (
        classified.withColumn("line_rank", F.row_number().over(line_window))
        .withColumn(
            "reject_reason",
            F.when(
                F.col("reject_reason").isNull() & (F.col("line_rank") > 1), "duplicate_line"
            ).otherwise(F.col("reject_reason")),
        )
        .cache()
    )
    try:
        accepted = classified.where(F.col("reject_reason").isNull())
        rejected = classified.where(F.col("reject_reason").isNotNull()).select(
            *items.columns, "reject_reason"
        )
        orders.write.mode("overwrite").parquet(str(out / "silver" / "orders"))
        products.write.mode("overwrite").parquet(str(out / "silver" / "products"))
        accepted.select(*items.columns).write.mode("overwrite").parquet(
            str(out / "silver" / "order_items")
        )
        rejected.write.mode("overwrite").parquet(str(out / "quarantine" / "order_items"))

        gold = (
            accepted.where(F.col("status") == "completed")
            .groupBy("order_date", "region", "category")
            .agg(
                F.countDistinct("order_id").alias("order_count"),
                F.round(F.sum("net_amount"), 2).alias("total_sales"),
            )
        )
        gold.orderBy("order_date", "region", "category").write.mode("overwrite").parquet(
            str(out / "gold" / "daily_sales")
        )
        return {
            "bronze_orders": bronze["orders"].count(),
            "bronze_items": bronze["order_items"].count(),
            "silver_orders": orders.count(),
            "silver_items": accepted.count(),
            "silver_products": products.count(),
            "rejected_items": rejected.count(),
            "gold_daily_sales": gold.count(),
        }
    finally:
        classified.unpersist()


def validate_medallion_outputs(spark: Any, out_dir: str | Path) -> dict[str, bool]:
    out = Path(out_dir)
    orders = spark.read.parquet(str(out / "silver" / "orders"))
    items = spark.read.parquet(str(out / "silver" / "order_items"))
    gold = spark.read.parquet(str(out / "gold" / "daily_sales"))

    order_checks = orders.agg(
        F.count("*").alias("rows"),
        F.countDistinct("order_id").alias("unique_ids"),
        F.count("order_date").alias("valid_dates"),
    ).first()
    invalid_qty = F.col("quantity").isNull() | (F.col("quantity") <= 0)
    gold_checks = gold.agg(
        F.count("*").alias("rows"),
        F.count_if(F.col("total_sales").isNull() | (F.col("total_sales") <= 0)).alias("bad_sales"),
    ).first()
    return {
        "silver_orders_unique": order_checks.rows == order_checks.unique_ids,
        "silver_orders_valid_dates": order_checks.rows == order_checks.valid_dates,
        "silver_items_positive_qty": items.where(invalid_qty).isEmpty(),
        "gold_non_empty": gold_checks.rows > 0,
        "gold_positive_sales": gold_checks.bad_sales == 0,
    }
