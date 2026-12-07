"""Grader for 102.01 — Cleaning messy data."""

import pandas as pd
import pytest

from pyclass import data


def test_parse_money_column(ex):
    s = pd.Series(["$1,234.50", " 42.00 ", "0", None, "bad"])
    got = ex.parse_money_column(s)
    assert isinstance(got, pd.Series), "return a pandas Series"
    assert got.iloc[0] == pytest.approx(1234.50)
    assert got.iloc[1] == pytest.approx(42.0)
    assert got.iloc[2] == pytest.approx(0.0)
    assert pd.isna(got.iloc[3]) and pd.isna(got.iloc[4]), "unparseable values should be NaN"


def test_parse_money_column__raw_orders(ex):
    raw_orders = data.load("orders", variant="raw")
    got = ex.parse_money_column(raw_orders["order_total"])
    assert got.isna().sum() == 0, "every raw order_total should parse to a number"
    assert (got > 0).all()


def test_parse_mixed_dates(ex):
    s = pd.Series(["2024-03-15", "03/15/2024", "15-Mar-2024", "not-a-date"])
    got = ex.parse_mixed_dates(s)
    assert pd.api.types.is_datetime64_any_dtype(got), "return a datetime64 Series"
    assert got.iloc[0] == pd.Timestamp("2024-03-15")
    assert got.iloc[1] == pd.Timestamp("2024-03-15")
    assert got.iloc[2] == pd.Timestamp("2024-03-15")
    assert pd.isna(got.iloc[3]), "bad dates should become NaT"


def test_parse_mixed_dates__raw_orders(ex):
    raw_orders = data.load("orders", variant="raw")
    got = ex.parse_mixed_dates(raw_orders["order_date"])
    assert got.isna().sum() == 0, "every raw order_date should parse"


def test_normalise_emails(ex):
    s = pd.Series(["  ALICE@Example.COM ", "bob@test.example", None])
    got = ex.normalise_emails(s)
    assert got.iloc[0] == "alice@example.com"
    assert got.iloc[1] == "bob@test.example"
    assert pd.isna(got.iloc[2]), "missing emails must stay missing"


def test_drop_exact_duplicates(ex):
    df = pd.DataFrame({"a": [1, 2, 1], "b": ["x", "y", "x"]})
    got = ex.drop_exact_duplicates(df)
    assert len(got) == 2
    assert list(got.index) == [0, 1], "reset the index after dropping duplicates"
    assert len(df) == 3, "do not mutate the input DataFrame"


def test_drop_exact_duplicates__raw_orders(ex):
    raw_orders = data.load("orders", variant="raw")
    clean_orders = data.load("orders", variant="clean")
    got = ex.drop_exact_duplicates(raw_orders)
    assert len(got) == len(clean_orders), "deduped raw orders should match clean row count"


def test_find_orphans(ex):
    items = data.load("order_items", variant="raw")
    products = data.load("products", variant="clean")
    got = ex.find_orphans(items, products)
    assert isinstance(got, pd.DataFrame)
    assert len(got) > 0, "raw tiny order_items contains orphan product_ids"
    assert not got["product_id"].isin(products["product_id"]).any()


def test_find_orphans__none_in_clean(ex):
    items = data.load("order_items", variant="clean")
    products = data.load("products", variant="clean")
    got = ex.find_orphans(items, products)
    assert len(got) == 0, "clean order_items has no orphan products"


def test_iqr_outliers(ex):
    s = pd.Series([10.0, 11.0, 12.0, 11.5, 10.5, 12.5, 500.0])
    got = ex.iqr_outliers(s)
    assert got.dtype == bool
    assert got.tolist() == [False, False, False, False, False, False, True]


def test_iqr_outliers__no_outliers(ex):
    s = pd.Series([10.0, 11.0, 12.0, 13.0, 14.0])
    got = ex.iqr_outliers(s)
    assert not got.any()
