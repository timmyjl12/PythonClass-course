"""Grader for 103.07 — Medallion architecture & Lakeflow pipelines."""

from __future__ import annotations

from datetime import date

from pyclass import data


def test_clean_orders_silver(ex, spark):
    rows = [
        ("O1", "2024-05-01", "S1", "completed", "100.00", "$110.50"),
        ("O1", "2024-05-01", "S1", "completed", "100.00", "$110.50"),  # duplicate
        ("O2", "05/02/2024", "S1", "completed", "50.00", "$1,234.50"),
        ("O3", "03-May-2024", "S1", "cancelled", "20.00", "22.00"),
        ("O4", "not-a-date", "S1", "completed", "10.00", "10.00"),
    ]
    raw = spark.createDataFrame(
        rows, ["order_id", "order_date", "store_id", "status", "net_sales", "order_total"]
    )
    clean = ex.clean_orders_silver(raw)
    assert clean.count() == 3, "Expected duplicate and unparseable date rows removed"
    by_id = {r["order_id"]: r for r in clean.collect()}
    assert by_id["O2"]["order_date"] == date(2024, 5, 2)
    assert by_id["O2"]["order_total"] == 1234.5
    assert by_id["O3"]["order_date"] == date(2024, 5, 3)


def test_clean_products_silver(ex, spark):
    rows = [
        ("P1", "  outdoor ", "12.5", "25.0"),
        ("P1", "outdoor", "12.5", "25.0"),
        ("P2", "SMALL APPLIANCES", "40.0", "80.0"),
    ]
    raw = spark.createDataFrame(rows, ["product_id", "category", "unit_cost", "list_price"])
    clean = ex.clean_products_silver(raw)
    assert clean.count() == 2
    cats = {r["product_id"]: r["category"] for r in clean.collect()}
    assert cats["P1"] == "Outdoor"
    assert cats["P2"] == "Small Appliances"


def test_build_gold_daily_sales(ex, spark):
    orders = spark.read.csv(str(data.path("orders", size="tiny")), header=True, inferSchema=True)
    items = spark.read.csv(
        str(data.path("order_items", size="tiny")), header=True, inferSchema=True
    )
    products = spark.read.csv(
        str(data.path("products", size="tiny")), header=True, inferSchema=True
    )
    stores = spark.read.csv(str(data.path("stores", size="tiny")), header=True, inferSchema=True)
    gold = ex.build_gold_daily_sales(orders, items, products, stores)
    assert gold.columns == ["order_date", "region", "category", "order_count", "total_sales"]
    assert gold.count() > 0
    sample = gold.first()
    assert sample["order_count"] >= 1
    assert sample["total_sales"] > 0


def test_check_expectations(ex, spark):
    df = spark.createDataFrame([(1, 10), (2, -5), (3, None)], ["id", "qty"])
    report = ex.check_expectations(df, {"positive_qty": "qty > 0", "has_id": "id IS NOT NULL"})
    assert report["positive_qty"] == {"passed": 1, "failed": 2, "ok": False}
    assert report["has_id"] == {"passed": 3, "failed": 0, "ok": True}
