"""Grader for 103.04 — Delta Lake."""

from __future__ import annotations


def test_write_and_read_delta(ex, spark_delta, tmp_path):
    path = str(tmp_path / "orders_delta")
    df = spark_delta.createDataFrame(
        [("O1", "web", 100.0), ("O2", "store", 250.0)],
        ["order_id", "channel", "net_sales"],
    )
    result = ex.write_and_read_delta(spark_delta, df, path)
    assert (tmp_path / "orders_delta" / "_delta_log").exists(), (
        "Expected a _delta_log directory — make sure you write with format('delta')"
    )
    assert result.count() == 2
    assert sorted(r["order_id"] for r in result.collect()) == ["O1", "O2"]


def test_upsert_delta(ex, spark_delta, tmp_path):
    path = str(tmp_path / "upsert_delta")
    initial = spark_delta.createDataFrame(
        [("O1", 100.0), ("O2", 200.0)],
        ["order_id", "net_sales"],
    )
    initial.write.format("delta").mode("overwrite").save(path)

    updates = spark_delta.createDataFrame(
        [("O2", 225.0), ("O3", 300.0)],
        ["order_id", "net_sales"],
    )
    result = ex.upsert_delta(spark_delta, path, updates, "order_id")
    rows = {r["order_id"]: r["net_sales"] for r in result.collect()}
    assert rows == {"O1": 100.0, "O2": 225.0, "O3": 300.0}


def test_read_version(ex, spark_delta, tmp_path):
    path = str(tmp_path / "timetravel_delta")
    v0 = spark_delta.createDataFrame([("O1", 100.0)], ["order_id", "net_sales"])
    v0.write.format("delta").mode("overwrite").save(path)

    v1 = spark_delta.createDataFrame([("O2", 200.0)], ["order_id", "net_sales"])
    v1.write.format("delta").mode("append").save(path)

    df_v0 = ex.read_version(spark_delta, path, 0)
    df_v1 = ex.read_version(spark_delta, path, 1)
    assert df_v0.count() == 1, "Version 0 should have 1 row"
    assert df_v1.count() == 2, "Version 1 should have 2 rows"


def test_append_with_new_column(ex, spark_delta, tmp_path):
    path = str(tmp_path / "evolve_delta")
    base = spark_delta.createDataFrame([("O1", 100.0)], ["order_id", "net_sales"])
    base.write.format("delta").mode("overwrite").save(path)

    extra = spark_delta.createDataFrame([("O2", 150.0, "VIP")], ["order_id", "net_sales", "tier"])
    result = ex.append_with_new_column(spark_delta, extra, path)
    assert "tier" in result.columns, "New column 'tier' should be present after schema evolution"
    rows = {r["order_id"]: r["tier"] for r in result.collect()}
    assert rows == {"O1": None, "O2": "VIP"}
