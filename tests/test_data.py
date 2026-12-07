"""V7 — dataset determinism, integrity, mess rates, seasonality (plan delta R6)."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from pyclass import data
from pyclass.data import build, schema
from pyclass.data.mess import RULES, make_raw
from pyclass.data.synth import build_tables

REPO = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def tiny() -> dict[str, pd.DataFrame]:
    return build_tables(schema.SIZES["tiny"], schema.DEFAULT_SEED)


@pytest.fixture(scope="module")
def small() -> dict[str, pd.DataFrame]:
    return build_tables(schema.SIZES["small"], schema.DEFAULT_SEED)


def test_committed_tiny_matches_generator(tmp_path: Path) -> None:
    """Scenario determinism: regenerating tiny reproduces the committed golden files byte-for-byte."""
    build.generate_size("tiny", out=tmp_path)
    committed = (REPO / "data" / "tiny" / "MANIFEST.sha256").read_text(encoding="utf-8")
    fresh = (tmp_path / "tiny" / "MANIFEST.sha256").read_text(encoding="utf-8")
    assert fresh == committed, (
        "tiny dataset drifted — rerun `course data generate --size tiny` and review"
    )


def test_same_seed_same_data_different_seed_different_data() -> None:
    a = build_tables(schema.SIZES["tiny"], 7)
    b = build_tables(schema.SIZES["tiny"], 7)
    c = build_tables(schema.SIZES["tiny"], 8)
    for name in schema.TABLES:
        pd.testing.assert_frame_equal(a[name], b[name])
    assert not a["orders"]["net_sales"].equals(c["orders"]["net_sales"])


@pytest.mark.parametrize("size", ["tiny", "small"])
def test_columns_match_contract(size: str, tiny, small) -> None:
    tables = tiny if size == "tiny" else small
    for name, cols in schema.TABLES.items():
        assert list(tables[name].columns) == list(cols), name


@pytest.mark.parametrize("size", ["tiny", "small"])
def test_primary_keys_unique(size: str, tiny, small) -> None:
    tables = tiny if size == "tiny" else small
    for name, key in schema.PRIMARY_KEYS.items():
        df = tables[name]
        assert not df.duplicated(list(key)).any(), f"{name} PK {key} not unique"
        assert df[list(key)].notna().all().all(), f"{name} PK has nulls"


@pytest.mark.parametrize("size", ["tiny", "small"])
def test_foreign_keys_resolve(size: str, tiny, small) -> None:
    tables = tiny if size == "tiny" else small
    for child, ccols, parent, pcols in schema.FOREIGN_KEYS:
        c = tables[child][list(ccols)].dropna()
        p = tables[parent][list(pcols)].drop_duplicates()
        merged = c.merge(p, left_on=list(ccols), right_on=list(pcols), how="left", indicator=True)
        orphans = int((merged["_merge"] == "left_only").sum())
        assert orphans == 0, f"{child}{ccols} -> {parent}: {orphans} orphans"


def test_money_reconciles(small) -> None:
    o, it = small["orders"].set_index("order_id"), small["order_items"]
    lines = it.groupby("order_id")["net_amount"].sum().round(2)
    assert (lines - o["net_sales"]).abs().max() < 0.01
    total = (o["net_sales"] + o["shipping_amount"] + o["tax_amount"]).round(2)
    assert (total - o["order_total"]).abs().max() < 0.01
    assert ((o["subtotal"] - o["discount_amount"] - o["net_sales"]).abs() < 0.011).all()
    assert (it.groupby("order_id").size() == o["item_count"]).all()


def test_returns_never_exceed_purchase(small) -> None:
    r = small["returns"].merge(
        small["order_items"], on=["order_id", "line_no"], suffixes=("_ret", "_buy")
    )
    assert (r["quantity_ret"] <= r["quantity_buy"]).all()
    assert (r["quantity_ret"] >= 1).all()
    orders = small["orders"].set_index("order_id")
    assert (orders.loc[r["order_id"], "status"] == "completed").all()
    assert (r["return_date"].to_numpy() > orders.loc[r["order_id"], "order_date"].to_numpy()).all()


def test_seasonality_and_growth(small) -> None:
    """Scenario seasonality: December is above the median month, and every year grows."""
    o = small["orders"][small["orders"]["status"] == "completed"]
    monthly = o.groupby(o["order_date"].dt.to_period("M"))["net_sales"].sum()
    by_month = monthly.groupby(monthly.index.month).mean()
    assert by_month[12] > by_month.median() * 1.2
    yearly = o.groupby(o["order_date"].dt.year)["net_sales"].sum()
    assert (yearly.diff().dropna() > 0).all()


def test_web_funnel_is_ordered(small) -> None:
    ev = small["web_events"]
    order = {"page_view": 0, "product_view": 1, "add_to_cart": 2, "checkout": 3, "purchase": 4}
    rank = ev["event_type"].map(order)
    assert (rank.groupby(ev["session_id"]).apply(lambda s: s.is_monotonic_increasing)).all()
    assert (ev["ingested_ts"] > ev["event_ts"]).all()
    counts = ev["event_type"].value_counts()
    assert counts["product_view"] > counts["add_to_cart"] > counts["checkout"] > counts["purchase"]


def test_raw_mess_rates_exact(tiny, small) -> None:
    """Scenario mess-documented: every rule fires at exactly max(1, round(rate*n)) rows."""
    for tables in (tiny, small):
        _, manifest = make_raw(tables, schema.DEFAULT_SEED)
        assert len(manifest) == len(RULES)
        for row in manifest.itertuples():
            n = len(tables[row.table])
            assert row.rows_affected == max(1, round(row.rate * n)), (row.table, row.mess_type)


def test_raw_mess_is_observable(small) -> None:
    raw, man = make_raw(small, schema.DEFAULT_SEED)
    get = dict(zip(man["mess_type"], man["rows_affected"], strict=True))
    o, it, c, p = raw["orders"], raw["order_items"], raw["customers"], raw["products"]
    assert o.duplicated().sum() == get["duplicate_rows"]
    o = o.drop_duplicates()  # duplicates copy other mess too; count each original row once
    assert (
        o["order_total"].map(lambda v: isinstance(v, str) and v.startswith("$")).sum()
        == get["currency_strings"]
    )
    assert (~o["order_date"].str.match(r"^\d{4}-\d{2}-\d{2}$")).sum() == get["mixed_date_formats"]
    assert (it["quantity"] < 0).sum() == get["negative_quantity"]
    assert (~it["product_id"].isin(small["products"]["product_id"])).sum() == get["orphan_product"]
    orig = c[~c["customer_id"].str.startswith("C9")]  # duplicate customers copy other mess too
    assert orig["email"].isna().sum() == get["missing_email"]
    assert (orig["state"].str.islower()).sum() == get["state_lowercase"]
    assert len(c) == len(small["customers"]) + get["duplicate_customer"]
    assert p["unit_cost"].isna().sum() == get["missing_cost"]


def test_public_api_loads_committed_tiny() -> None:
    orders = data.load("orders")
    assert len(orders) == schema.SIZES["tiny"].orders
    assert pd.api.types.is_datetime64_any_dtype(orders["order_date"])
    assert set(data.tables()) == set(schema.TABLES)
    assert data.describe()["table"].nunique() == len(schema.TABLES)
    raw = data.load("orders", variant="raw")
    assert pd.api.types.is_string_dtype(raw["order_total"])  # currency strings survive as text
    with pytest.raises(KeyError):
        data.path("nope")


@pytest.mark.slow
def test_large_streams_under_memory_budget(tmp_path: Path) -> None:
    """V8 — large generation stays under 2 GB peak RSS (runs in a subprocess so it can be measured)."""
    psutil = pytest.importorskip("psutil")
    import subprocess
    import sys
    import threading

    code = f"from pyclass.data.build import generate_size; generate_size('large', out=__import__('pathlib').Path(r'{tmp_path}'))"
    proc = subprocess.Popen([sys.executable, "-c", code])
    peak = 0
    p = psutil.Process(proc.pid)
    done = threading.Event()

    def watch() -> None:
        nonlocal peak
        while not done.is_set():
            try:
                peak = max(peak, p.memory_info().rss)
            except psutil.Error:
                break
            done.wait(0.2)

    t = threading.Thread(target=watch)
    t.start()
    rc = proc.wait(timeout=3600)
    done.set()
    t.join()
    assert rc == 0
    assert peak < 2 * 1024**3, f"peak RSS {peak / 1024**3:.2f} GB"
    parts = list((tmp_path / "large" / "clean" / "orders").glob("part-*.parquet"))
    assert len(parts) >= 2
    total = sum(pd.read_parquet(f, columns=["order_id"]).shape[0] for f in parts)
    assert total == schema.SIZES["large"].orders
    np.testing.assert_equal(total, schema.SIZES["large"].orders)
