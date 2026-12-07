"""Grader for 101.19 · Capstone: monthly sales report to Excel."""

import openpyxl
import pandas as pd
import pytest

from pyclass import data


def _expected_kpis(orders: pd.DataFrame) -> dict[str, int | float]:
    completed = orders[orders["status"] == "completed"]
    count = len(completed)
    net = round(float(completed["net_sales"].sum()), 2)
    aov = round(net / count, 2) if count else 0.0
    cancel = round((orders["status"] == "cancelled").mean() * 100.0, 1) if len(orders) else 0.0
    return {"orders": count, "net_sales": net, "aov": aov, "cancel_rate": cancel}


def _expected_monthly(orders: pd.DataFrame) -> pd.DataFrame:
    comp = orders[orders["status"] == "completed"].copy()
    comp["month"] = pd.to_datetime(comp["order_date"]).dt.strftime("%Y-%m")
    comp["year"] = comp["month"].str.slice(0, 4)
    monthly = (
        comp.groupby(["year", "month"], as_index=False)
        .agg(orders=("order_id", "count"), net_sales=("net_sales", "sum"))
        .sort_values("month")
        .reset_index(drop=True)
    )
    monthly["net_sales"] = monthly["net_sales"].round(2)
    monthly["ytd_net_sales"] = monthly.groupby("year")["net_sales"].cumsum().round(2)
    return monthly[["month", "orders", "net_sales", "ytd_net_sales"]]


def _expected_pivot(
    orders: pd.DataFrame,
    order_items: pd.DataFrame,
    products: pd.DataFrame,
    stores: pd.DataFrame,
) -> pd.DataFrame:
    comp = orders[orders["status"] == "completed"][["order_id", "store_id"]]
    merged = (
        comp.merge(stores[["store_id", "region"]], on="store_id", how="left")
        .merge(order_items[["order_id", "product_id", "net_amount"]], on="order_id", how="inner")
        .merge(products[["product_id", "category"]], on="product_id", how="left")
    )
    pivot = pd.pivot_table(
        merged,
        index="region",
        columns="category",
        values="net_amount",
        aggfunc="sum",
        fill_value=0.0,
    ).round(2)
    pivot.index.name = "region"
    return pivot


def _expected_top_products(
    orders: pd.DataFrame,
    order_items: pd.DataFrame,
    products: pd.DataFrame,
    n: int,
) -> pd.DataFrame:
    comp = orders[orders["status"] == "completed"][["order_id"]]
    lines = comp.merge(
        order_items[["order_id", "product_id", "quantity", "net_amount"]],
        on="order_id",
        how="inner",
    )
    out = (
        lines.groupby("product_id", as_index=False)
        .agg(units=("quantity", "sum"), net_sales=("net_amount", "sum"))
        .merge(products[["product_id", "product_name", "category"]], on="product_id", how="left")
        .sort_values(["net_sales", "product_id"], ascending=[False, True])
        .head(n)
        .reset_index(drop=True)
    )
    out["net_sales"] = out["net_sales"].round(2)
    return out[["product_id", "product_name", "category", "units", "net_sales"]]


def test_kpis(ex):
    orders = data.load("orders")
    result = ex.kpis(orders)
    expected = _expected_kpis(orders)
    assert set(result.keys()) == {"orders", "net_sales", "aov", "cancel_rate"}
    assert result["orders"] == expected["orders"]
    assert result["net_sales"] == pytest.approx(expected["net_sales"])
    assert result["aov"] == pytest.approx(expected["aov"])
    assert result["cancel_rate"] == pytest.approx(expected["cancel_rate"])


def test_kpis__all_cancelled(ex):
    df = pd.DataFrame({"status": ["cancelled", "cancelled"], "net_sales": [10.0, 20.0]})
    result = ex.kpis(df)
    assert result == {"orders": 0, "net_sales": 0.0, "aov": 0.0, "cancel_rate": 100.0}


def test_sales_by_month(ex):
    orders = data.load("orders")
    result = ex.sales_by_month(orders)
    expected = _expected_monthly(orders)
    assert list(result.columns) == ["month", "orders", "net_sales", "ytd_net_sales"]
    assert result["month"].is_monotonic_increasing
    pd.testing.assert_frame_equal(
        result.reset_index(drop=True),
        expected.reset_index(drop=True),
        check_dtype=False,
    )


def test_sales_by_month__ytd_resets_at_year_boundary(ex):
    df = pd.DataFrame(
        {
            "order_id": ["O1", "O2", "O3", "O4", "O5"],
            "order_date": [
                "2024-11-10",
                "2024-12-05",
                "2024-12-20",
                "2025-01-03",
                "2025-02-14",
            ],
            "status": ["completed", "completed", "cancelled", "completed", "completed"],
            "net_sales": [100.0, 150.0, 999.0, 40.0, 60.0],
        }
    )
    result = ex.sales_by_month(df)
    assert result[["month", "orders", "net_sales", "ytd_net_sales"]].to_dict("records") == [
        {"month": "2024-11", "orders": 1, "net_sales": 100.0, "ytd_net_sales": 100.0},
        {"month": "2024-12", "orders": 1, "net_sales": 150.0, "ytd_net_sales": 250.0},
        {"month": "2025-01", "orders": 1, "net_sales": 40.0, "ytd_net_sales": 40.0},
        {"month": "2025-02", "orders": 1, "net_sales": 60.0, "ytd_net_sales": 100.0},
    ]


def test_region_category_pivot(ex):
    orders = data.load("orders")
    order_items = data.load("order_items")
    products = data.load("products")
    stores = data.load("stores")
    result = ex.region_category_pivot(orders, order_items, products, stores)
    expected = _expected_pivot(orders, order_items, products, stores)
    assert result.index.name == "region"
    assert not result.isna().any().any(), "fill missing region/category pairs with 0.0"
    assert float(result.values.sum()) > 0.0, "pivot values must not be all zeros"
    pd.testing.assert_frame_equal(
        result.sort_index().sort_index(axis=1),
        expected.sort_index().sort_index(axis=1),
        check_dtype=False,
        check_names=False,
    )


def test_top_products(ex):
    orders = data.load("orders")
    order_items = data.load("order_items")
    products = data.load("products")
    result = ex.top_products(orders, order_items, products, n=5)
    expected = _expected_top_products(orders, order_items, products, n=5)
    assert list(result.columns) == ["product_id", "product_name", "category", "units", "net_sales"]
    pd.testing.assert_frame_equal(
        result.reset_index(drop=True),
        expected.reset_index(drop=True),
        check_dtype=False,
    )


def test_build_report(ex, tmp_path):
    orders = data.load("orders")
    order_items = data.load("order_items")
    products = data.load("products")
    stores = data.load("stores")
    out_file = tmp_path / "harbor_monthly_report.xlsx"

    returned = ex.build_report(orders, order_items, products, stores, out_file)
    assert returned == out_file
    assert out_file.exists(), "build_report must write the workbook to out_path"

    expected_kpis = _expected_kpis(orders)
    expected_monthly = _expected_monthly(orders)
    expected_pivot = _expected_pivot(orders, order_items, products, stores)
    expected_top = _expected_top_products(orders, order_items, products, n=10)

    wb = openpyxl.load_workbook(out_file)
    assert wb.sheetnames == [
        "Summary",
        "Sales by Month",
        "Region x Category",
        "Top 10 Products",
    ]

    # Summary sheet values against independent KPIs
    ws_sum = wb["Summary"]
    assert ws_sum["A1"].value == "Metric"
    assert ws_sum["B1"].value == "Value"
    assert ws_sum["B2"].value == expected_kpis["orders"]
    assert ws_sum["B3"].value == pytest.approx(expected_kpis["net_sales"])
    assert ws_sum["B4"].value == pytest.approx(expected_kpis["aov"])
    assert ws_sum["B5"].value == pytest.approx(expected_kpis["cancel_rate"])

    # Sales by Month headers, values, and chart series reference
    ws_month = wb["Sales by Month"]
    headers = [ws_month.cell(row=1, column=c).value for c in range(1, 5)]
    assert headers == ["month", "orders", "net_sales", "ytd_net_sales"]
    assert ws_month.max_row == len(expected_monthly) + 1
    assert ws_month["A2"].value == expected_monthly.iloc[0]["month"]
    assert ws_month["C2"].value == pytest.approx(float(expected_monthly.iloc[0]["net_sales"]))
    last_row = len(expected_monthly) + 1
    assert ws_month.cell(row=last_row, column=1).value == expected_monthly.iloc[-1]["month"]
    assert ws_month.cell(row=last_row, column=4).value == pytest.approx(
        float(expected_monthly.iloc[-1]["ytd_net_sales"])
    )
    assert len(ws_month._charts) >= 1, "Sales by Month sheet must include a native Excel chart"
    chart = ws_month._charts[0]
    assert len(chart.series) >= 1
    val_ref = chart.series[0].val.numRef.f
    assert "Sales by Month" in val_ref, f"chart must reference Sales by Month, got {val_ref}"
    assert f"$C$2:$C${last_row}" in val_ref, f"chart must reference net_sales range, got {val_ref}"

    # Region x Category sheet values
    ws_piv = wb["Region x Category"]
    assert ws_piv["A1"].value == "region"
    assert ws_piv.max_row == len(expected_pivot) + 1
    first_region = expected_pivot.index[0]
    first_cat = expected_pivot.columns[0]
    assert ws_piv["A2"].value == first_region
    assert ws_piv["B1"].value == first_cat
    assert ws_piv["B2"].value == pytest.approx(float(expected_pivot.loc[first_region, first_cat]))

    # Top 10 Products headers and top row
    ws_top = wb["Top 10 Products"]
    assert ws_top["A1"].value == "product_id"
    assert ws_top.max_row == len(expected_top) + 1
    assert ws_top["A2"].value == expected_top.iloc[0]["product_id"]
    assert ws_top["D2"].value == int(expected_top.iloc[0]["units"])
    assert ws_top["E2"].value == pytest.approx(float(expected_top.iloc[0]["net_sales"]))
