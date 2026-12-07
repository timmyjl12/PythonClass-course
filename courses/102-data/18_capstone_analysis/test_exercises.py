"""Grader for 102.18 (uses the committed tiny dataset and tmp_path)."""

import math
from pathlib import Path

import pandas as pd
import pytest

from pyclass import data


@pytest.fixture(scope="module")
def tables():
    return {
        "raw": data.load("orders", variant="raw"),
        "clean": data.load("orders"),
        "stores": data.load("stores"),
        "targets": data.load("sales_targets"),
    }


@pytest.fixture(scope="module")
def avt(tables):
    """Reference comparison built from the CLEAN variant, independent of the learner's code."""
    done = tables["clean"][tables["clean"]["status"] == "completed"]
    j = done.merge(tables["stores"][["store_id", "region"]], on="store_id")
    j["month"] = j["order_date"].dt.to_period("M").dt.to_timestamp()
    act = j.groupby(["month", "region"])["net_sales"].sum().rename("actual").reset_index()
    t = tables["targets"].rename(columns={"target_net_sales": "target"})
    out = t.merge(act, on=["month", "region"], how="left").fillna({"actual": 0.0})
    out["variance"] = out["actual"] - out["target"]
    out["attainment_pct"] = out["actual"] / out["target"].where(out["target"].ne(0)) * 100
    return out


def test_load_and_clean(ex, tables):
    got = ex.load_and_clean(tables["raw"])
    assert isinstance(got, pd.DataFrame), "return a DataFrame"
    assert got["order_id"].is_unique, "drop duplicate rows / order_ids"
    assert pd.api.types.is_datetime64_any_dtype(got["order_date"]), "parse order_date"
    assert pd.api.types.is_numeric_dtype(got["order_total"]), "order_total must be numeric"
    assert (got["status"] == "completed").all(), "keep only completed orders"
    want = tables["clean"].query("status == 'completed'")
    assert len(got) == len(want), "after cleaning, the completed orders match the clean data"
    assert math.isclose(got["order_total"].sum(), want["order_total"].sum(), abs_tol=0.05)


def test_load_and_clean__does_not_mutate_input(ex, tables):
    raw = tables["raw"]
    before = raw.copy()
    ex.load_and_clean(raw)
    pd.testing.assert_frame_equal(raw, before, obj="input DataFrame (do not modify it)")


def test_actual_vs_target(ex, tables, avt):
    clean = tables["clean"][tables["clean"]["status"] == "completed"]
    got = ex.actual_vs_target(clean, tables["stores"], tables["targets"])
    assert list(got.columns) == [
        "month",
        "region",
        "actual",
        "target",
        "variance",
        "attainment_pct",
    ]
    assert len(got) == len(tables["targets"]), "keep every target row (left join)"
    assert not got.duplicated(["month", "region"]).any(), "one row per month x region"
    keys = ["month", "region", "target"]
    expected = avt.sort_values(["month", "region"]).reset_index(drop=True)
    pd.testing.assert_frame_equal(got[keys], expected[keys], check_dtype=False, check_exact=True)
    for column, tolerance in {
        "actual": 0.0051,
        "variance": 0.0051,
        "attainment_pct": 0.0501,
    }.items():
        pd.testing.assert_series_equal(
            got[column], expected[column], check_dtype=False, atol=tolerance, rtol=0.0
        )


def test_actual_vs_target__missing_actual_and_zero_target(ex):
    """A wrong implementation that inner-joins, swaps regions, or crashes on zero target fails."""
    orders = pd.DataFrame(
        {
            "order_id": ["O1", "O2"],
            "store_id": ["S1", "S2"],
            "order_date": pd.to_datetime(["2025-01-10", "2025-01-15"]),
            "net_sales": [120.0, 50.0],
        }
    )
    stores = pd.DataFrame({"store_id": ["S1", "S2"], "region": ["North", "South"]})
    targets = pd.DataFrame(
        {
            "month": pd.to_datetime(["2025-01-01", "2025-01-01", "2025-02-01"]),
            "region": ["North", "South", "North"],
            "target_net_sales": [100.0, 0.0, 200.0],
        }
    )
    got = ex.actual_vs_target(orders, stores, targets).set_index(["month", "region"])
    assert got.loc[(pd.Timestamp("2025-01-01"), "North"), "actual"] == pytest.approx(120.0)
    assert got.loc[(pd.Timestamp("2025-01-01"), "North"), "attainment_pct"] == pytest.approx(120.0)
    assert got.loc[(pd.Timestamp("2025-01-01"), "South"), "actual"] == pytest.approx(50.0)
    assert math.isnan(got.loc[(pd.Timestamp("2025-01-01"), "South"), "attainment_pct"])
    assert got.loc[(pd.Timestamp("2025-02-01"), "North"), "actual"] == pytest.approx(0.0)
    assert got.loc[(pd.Timestamp("2025-02-01"), "North"), "variance"] == pytest.approx(-200.0)
    assert got.loc[(pd.Timestamp("2025-02-01"), "North"), "attainment_pct"] == pytest.approx(0.0)


def test_region_gap(ex, avt):
    """Uses an interior window (Q3) so an implementation ignoring `end` fails."""
    got = ex.region_gap(avt, "Northeast", "2025-07-01", "2025-09-01")
    assert set(got) == {"region", "actual", "target", "variance", "attainment_pct", "months"}
    sub = avt[
        (avt["region"] == "Northeast")
        & (avt["month"] >= "2025-07-01")
        & (avt["month"] <= "2025-09-01")
    ]
    expected_actual = round(float(sub["actual"].sum()), 2)
    expected_target = round(float(sub["target"].sum()), 2)
    expected_att = round(expected_actual / expected_target * 100, 1) if expected_target else 0.0
    assert got["region"] == "Northeast" and got["months"] == 3
    assert math.isclose(got["actual"], expected_actual, abs_tol=0.01)
    assert math.isclose(got["target"], expected_target, abs_tol=0.01)
    assert math.isclose(got["variance"], round(expected_actual - expected_target, 2), abs_tol=0.02)
    assert math.isclose(got["attainment_pct"], expected_att, abs_tol=0.1)


def test_quarter_forecast(ex):
    idx = pd.date_range("2024-01-01", periods=6, freq="MS")
    got = ex.quarter_forecast(pd.Series([100.0, 120, 140, 160, 180, 200], index=idx), periods=3)
    assert isinstance(got, pd.Series) and got.name == "forecast"
    assert list(got.index) == list(pd.date_range("2024-07-01", periods=3, freq="MS"))
    assert got.tolist() == pytest.approx([220.0, 240.0, 260.0], abs=0.01)


def test_quarter_forecast__non_negative(ex):
    idx = pd.date_range("2024-01-01", periods=4, freq="MS")
    got = ex.quarter_forecast(pd.Series([30.0, 20, 10, 0], index=idx), periods=3)
    assert (got >= 0).all(), "sales forecasts must be clipped at 0"


def test_write_findings(ex, tmp_path):
    summary = {
        "region": "Northeast",
        "actual": 7800.0,
        "target": 9200.0,
        "variance": -1400.0,
        "attainment_pct": 84.8,
        "months": 3,
    }
    fc = pd.Series(
        [1500.0, 1600.0, 1700.0], index=pd.date_range("2026-01-01", periods=3, freq="MS")
    )
    out = tmp_path / "report" / "findings.md"
    assert Path(ex.write_findings(summary, fc, out)) == out
    text = out.read_text(encoding="utf-8")
    for needle in ("Northeast", "7,800.00", "9,200.00", "84.8", "2026-01", "2026-03"):
        assert needle in text, f"findings should mention {needle!r}"
