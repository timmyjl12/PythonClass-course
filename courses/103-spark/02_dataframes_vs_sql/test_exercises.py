"""Grader for 103.02 — DataFrames vs SQL."""

from __future__ import annotations

import pytest

from pyclass import data


@pytest.fixture(scope="module")
def orders_df(spark):
    return spark.read.csv(
        str(data.path("orders", size="tiny", fmt="csv")),
        header=True,
        inferSchema=True,
    )


@pytest.fixture(scope="module")
def expected_channels():
    orders = data.load("orders", size="tiny")
    summary = (
        orders[orders.status == "completed"]
        .groupby("channel", as_index=False)
        .agg(orders=("order_id", "size"), net_sales=("net_sales", "sum"))
        .sort_values("net_sales", ascending=False)
        .round({"net_sales": 2})
    )
    return list(summary.itertuples(index=False, name=None))


def test_channel_summary_df(ex, orders_df, expected_channels):
    result = ex.channel_summary_df(orders_df)
    assert result.columns == ["channel", "orders", "net_sales"]
    assert [tuple(row) for row in result.collect()] == expected_channels, (
        "Count and sum only completed orders, then sort by total net sales descending."
    )


def test_channel_summary_sql(ex, spark, orders_df, expected_channels):
    result = ex.channel_summary_sql(spark, orders_df)
    assert result.columns == ["channel", "orders", "net_sales"]
    assert [tuple(row) for row in result.collect()] == expected_channels, (
        "The SQL report must match the completed-order totals and order counts."
    )


def test_build_order_schema(ex):
    from pyspark.sql.types import DoubleType, StringType, StructType

    schema = ex.build_order_schema()
    assert isinstance(schema, StructType)
    names = [f.name for f in schema.fields]
    assert names == ["order_id", "customer_id", "channel", "net_sales"]
    by_name = {f.name: f for f in schema.fields}
    for name in ("order_id", "customer_id", "channel"):
        assert isinstance(by_name[name].dataType, StringType), f"Read {name} as text."
    assert [f.nullable for f in schema.fields] == [False, True, True, True]
    assert isinstance(by_name["net_sales"].dataType, DoubleType)


def test_read_csv_with_schema__drops_malformed(ex, spark, tmp_path):
    csv_file = tmp_path / "sample.csv"
    csv_file.write_text(
        "order_id,customer_id,channel,net_sales\n"
        "O001,C001,web,49.99\n"
        "O002,C002,store,NOT_A_NUMBER\n"
        "O003,C003,mobile,120.50\n",
        encoding="utf-8",
    )
    from pyspark.sql.types import DoubleType, StringType, StructField, StructType

    schema = StructType(
        [StructField(name, StringType()) for name in ("order_id", "customer_id", "channel")]
        + [StructField("net_sales", DoubleType())]
    )
    df = ex.read_csv_with_schema(spark, str(csv_file), schema)
    # Read every column; a count alone can prune the column with malformed data.
    sales = {row.order_id: row.net_sales for row in df.collect()}
    assert sales == {"O001": 49.99, "O003": 120.50}, "Drop the row with invalid net_sales."
