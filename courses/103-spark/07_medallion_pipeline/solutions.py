"""Reference solutions for 103.07 — Medallion architecture & Lakeflow pipelines."""

from __future__ import annotations

from typing import Any

from pyspark.sql import functions as F


def clean_orders_silver(raw_orders_df: Any) -> Any:
    date_str = F.col("order_date").cast("string")
    parsed_date = F.coalesce(
        F.try_to_date(date_str, "yyyy-MM-dd"),
        F.try_to_date(date_str, "MM/dd/yyyy"),
        F.try_to_date(date_str, "dd-MMM-yyyy"),
    )
    cleaned_total = F.regexp_replace(F.col("order_total").cast("string"), r"[$,\s]", "").cast(
        "double"
    )
    return (
        raw_orders_df.withColumn("order_date", parsed_date)
        .withColumn("order_total", cleaned_total)
        .withColumn("net_sales", F.col("net_sales").cast("double"))
        .filter(F.col("order_id").isNotNull() & F.col("order_date").isNotNull())
        .dropDuplicates(["order_id"])
    )


def clean_products_silver(raw_products_df: Any) -> Any:
    return (
        raw_products_df.withColumn("category", F.initcap(F.trim(F.col("category"))))
        .withColumn("unit_cost", F.col("unit_cost").cast("double"))
        .withColumn("list_price", F.col("list_price").cast("double"))
        .dropDuplicates(["product_id"])
    )


def build_gold_daily_sales(
    silver_orders_df: Any,
    silver_items_df: Any,
    silver_products_df: Any,
    stores_df: Any,
) -> Any:
    return (
        silver_orders_df.filter(F.col("status") == "completed")
        .select("order_id", "order_date", "store_id")
        .join(silver_items_df.select("order_id", "product_id", "net_amount"), on="order_id")
        .join(silver_products_df.select("product_id", "category"), on="product_id")
        .join(stores_df.select("store_id", "region"), on="store_id")
        .groupBy("order_date", "region", "category")
        .agg(
            F.countDistinct("order_id").alias("order_count"),
            F.round(F.sum("net_amount"), 2).alias("total_sales"),
        )
        .orderBy("order_date", "region", "category")
    )


def check_expectations(df: Any, rules: dict[str, str]) -> dict[str, dict[str, int | bool]]:
    total = df.count()
    report: dict[str, dict[str, int | bool]] = {}
    for name, expr_str in rules.items():
        passed = df.filter(F.expr(expr_str)).count()
        failed = total - passed
        report[name] = {"passed": passed, "failed": failed, "ok": failed == 0}
    return report
