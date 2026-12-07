"""Grader for 103.10 — Capstone: end-to-end medallion pipeline."""

from __future__ import annotations

import pandas as pd
import pytest

from pyclass import data

LINE_KEY = ["order_id", "line_no"]
GOLD_KEY = ["order_date", "region", "category"]


def pandas_reference(raw):
    orders = raw["orders"].drop_duplicates("order_id").copy()
    orders["order_date"] = pd.to_datetime(orders["order_date"], format="mixed", errors="coerce")
    orders = orders.dropna(subset=["order_id", "order_date"])
    products = raw["products"].drop_duplicates("product_id").copy()
    categories = products.set_index("product_id")["category"].str.strip().str.title()
    regions = raw["stores"].set_index("store_id")["region"]
    lines = raw["order_items"].copy()
    for column in ("line_no", "quantity", "net_amount"):
        lines[column] = pd.to_numeric(lines[column], errors="coerce")

    # Lookups operate on raw files, independently of all Spark-written tables.
    lookup = orders.set_index("order_id")
    lines["order_date"] = lines["order_id"].map(lookup["order_date"])
    lines["region"] = lines["order_id"].map(lookup["store_id"]).map(regions)
    lines["category"] = lines["product_id"].map(categories)
    assert not lines.duplicated(LINE_KEY).any(), "The tiny fixture must have unique line keys"
    missing_key = lines[LINE_KEY].isna().any(axis=1)
    bad_qty = lines["quantity"].isna() | lines["quantity"].le(0)
    reasons = pd.Series(pd.NA, index=lines.index, dtype="string")
    for invalid, reason in (
        (missing_key, "invalid_key"),
        (bad_qty, "invalid_quantity"),
        (lines["order_date"].isna(), "unknown_order"),
        (lines["category"].isna(), "unknown_product"),
        (lines["region"].isna(), "unknown_store"),
        (lines["net_amount"].isna(), "invalid_net_amount"),
    ):
        reasons.loc[reasons.isna() & invalid] = reason
    accepted = lines.loc[reasons.isna()]
    rejected = lines.loc[reasons.notna(), LINE_KEY].assign(reject_reason=reasons.dropna())
    completed = accepted.loc[accepted["order_id"].map(lookup["status"]).eq("completed")]
    gold = completed.groupby(GOLD_KEY, as_index=False).agg(
        order_count=("order_id", "nunique"), total_sales=("net_amount", "sum")
    )
    gold["total_sales"] = gold["total_sales"].round(2)
    return orders, products, accepted, rejected, gold


def sorted_by(frame, keys):
    return frame.sort_values(keys).reset_index(drop=True)


def test_run_pipeline__raw_keyed_reconciliation_and_rerun(ex, spark, tmp_path):
    raw_path = data.path("orders", size="tiny", variant="raw", fmt="csv").parent
    out = tmp_path / "lakehouse"
    raw = {
        name: pd.read_csv(raw_path / f"{name}.csv", dtype=str)
        for name in ("orders", "order_items", "products", "stores")
    }
    orders, products, accepted, rejected, expected_gold = pandas_reference(raw)
    assert {"unknown_product", "invalid_quantity"} <= set(rejected["reject_reason"])
    completed_ids = set(orders.loc[orders["status"].eq("completed"), "order_id"])
    assert (
        rejected.loc[rejected["reject_reason"].eq("unknown_product"), "order_id"]
        .isin(completed_ids)
        .any()
    )

    counts = ex.run_pipeline(spark, raw_path, out)
    assert counts == {
        "bronze_orders": len(raw["orders"]),
        "bronze_items": len(raw["order_items"]),
        "silver_orders": len(orders),
        "silver_items": len(accepted),
        "silver_products": len(products),
        "rejected_items": len(rejected),
        "gold_daily_sales": len(expected_gold),
    }
    assert counts["bronze_items"] == counts["silver_items"] + counts["rejected_items"]

    keys_by_table = {
        **{f"bronze/{name}": list(table.columns) for name, table in raw.items()},
        "silver/orders": ["order_id"],
        "silver/products": ["product_id"],
        "silver/order_items": LINE_KEY,
        "quarantine/order_items": LINE_KEY,
        "gold/daily_sales": GOLD_KEY,
    }

    def snapshot():
        return {
            name: sorted_by(pd.read_parquet(out / name), keys)
            for name, keys in keys_by_table.items()
        }

    first = snapshot()
    for name, raw_table in raw.items():
        pd.testing.assert_frame_equal(
            first[f"bronze/{name}"], sorted_by(raw_table, list(raw_table))
        )
    saved_orders = first["silver/orders"][["order_id", "order_date"]].copy()
    saved_orders["order_date"] = pd.to_datetime(saved_orders["order_date"])
    pd.testing.assert_frame_equal(
        saved_orders, sorted_by(orders[["order_id", "order_date"]], ["order_id"]), check_dtype=False
    )
    assert len(first["silver/products"]) == len(products)
    pd.testing.assert_frame_equal(
        first["silver/order_items"][LINE_KEY],
        sorted_by(accepted[LINE_KEY], LINE_KEY),
        check_dtype=False,
    )
    pd.testing.assert_frame_equal(
        first["quarantine/order_items"][list(rejected.columns)],
        sorted_by(rejected, LINE_KEY),
        check_dtype=False,
    )
    saved_gold = first["gold/daily_sales"].copy()
    saved_gold["order_date"] = pd.to_datetime(saved_gold["order_date"])
    expected_gold = sorted_by(expected_gold, GOLD_KEY)
    pd.testing.assert_frame_equal(saved_gold[GOLD_KEY], expected_gold[GOLD_KEY], check_dtype=False)
    pd.testing.assert_frame_equal(saved_gold, expected_gold, check_dtype=False, rtol=0, atol=0.01)

    assert ex.run_pipeline(spark, raw_path, out) == counts
    for name, rerun in snapshot().items():
        pd.testing.assert_frame_equal(rerun, first[name], obj=f"rerun of {name}")


@pytest.mark.parametrize("corrupt", [False, True], ids=["valid", "corrupt"])
def test_validate_medallion_outputs__reads_physical_tables(ex, spark, tmp_path, corrupt):
    orders = [("O1", "2025-04-02")]
    if corrupt:
        orders.append(("O1", None))
    spark.createDataFrame(orders, "order_id string, order_date string").selectExpr(
        "order_id", "cast(order_date as date) as order_date"
    ).write.parquet(str(tmp_path / "silver" / "orders"))
    spark.createDataFrame(
        [("O1", 1, 0 if corrupt else 2)], "order_id string, line_no int, quantity int"
    ).write.parquet(str(tmp_path / "silver" / "order_items"))
    spark.createDataFrame(
        [("2025-04-02", "Online", "Kitchen", 1, -0.01 if corrupt else 20.0)],
        "order_date string, region string, category string, order_count long, total_sales double",
    ).selectExpr(
        "cast(order_date as date) as order_date", "region", "category", "order_count", "total_sales"
    ).write.parquet(str(tmp_path / "gold" / "daily_sales"))
    assert ex.validate_medallion_outputs(spark, tmp_path) == {
        "silver_orders_unique": not corrupt,
        "silver_orders_valid_dates": not corrupt,
        "silver_items_positive_qty": not corrupt,
        "gold_non_empty": True,
        "gold_positive_sales": not corrupt,
    }
