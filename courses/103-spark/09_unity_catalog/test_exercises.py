"""Grader for 103.09 — Unity Catalog & data governance."""

from __future__ import annotations

import pytest


def test_three_part_name(ex):
    assert ex.three_part_name("Harbor", " Gold ", "daily_sales") == "harbor.gold.daily_sales"
    with pytest.raises(ValueError):
        ex.three_part_name("harbor-prod", "gold", "orders")
    with pytest.raises(ValueError):
        ex.three_part_name("", "gold", "orders")


def test_parse_three_part_name(ex):
    assert ex.parse_three_part_name("harbor.silver.orders") == ("harbor", "silver", "orders")
    with pytest.raises(ValueError):
        ex.parse_three_part_name("silver.orders")
    with pytest.raises(ValueError):
        ex.parse_three_part_name("harbor..orders")


def test_build_grant_sql(ex):
    sql = ex.build_grant_sql("select", "table", "harbor.gold.daily_sales", "analysts")
    assert sql == "GRANT SELECT ON TABLE harbor.gold.daily_sales TO `analysts`;"
    with pytest.raises(ValueError):
        ex.build_grant_sql("", "table", "harbor.gold.daily_sales", "analysts")


def test_volume_path(ex):
    assert ex.volume_path("harbor", "raw", "landing") == "/Volumes/harbor/raw/landing"
    assert (
        ex.volume_path("harbor", "raw", "landing", "/orders/", "2025.csv")
        == "/Volumes/harbor/raw/landing/orders/2025.csv"
    )
    with pytest.raises(ValueError):
        ex.volume_path("harbor", "", "landing")
