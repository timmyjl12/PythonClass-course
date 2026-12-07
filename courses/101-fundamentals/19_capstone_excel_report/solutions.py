"""Reference solutions for 101.19."""

from pathlib import Path

import pandas as pd


def kpis(orders: pd.DataFrame) -> dict[str, int | float]:
    """Compute summary KPIs: orders, net_sales, aov, cancel_rate."""
    total_rows = len(orders)
    completed = orders[orders["status"] == "completed"]
    completed_count = len(completed)
    net_sales = round(float(completed["net_sales"].sum()), 2)
    aov = round(net_sales / completed_count, 2) if completed_count else 0.0
    cancelled_count = int((orders["status"] == "cancelled").sum())
    cancel_rate = round(cancelled_count / total_rows * 100, 1) if total_rows else 0.0
    return {
        "orders": completed_count,
        "net_sales": net_sales,
        "aov": aov,
        "cancel_rate": cancel_rate,
    }


def sales_by_month(orders: pd.DataFrame) -> pd.DataFrame:
    """Monthly completed sales with running YTD net_sales."""
    completed = orders[orders["status"] == "completed"].copy()
    if completed.empty:
        return pd.DataFrame(columns=["month", "orders", "net_sales", "ytd_net_sales"])

    completed["month"] = pd.to_datetime(completed["order_date"]).dt.strftime("%Y-%m")
    completed["year"] = completed["month"].str.slice(0, 4)

    monthly = (
        completed.groupby(["year", "month"], as_index=False)
        .agg(orders=("order_id", "count"), net_sales=("net_sales", "sum"))
        .sort_values("month")
        .reset_index(drop=True)
    )
    monthly["net_sales"] = monthly["net_sales"].round(2)
    monthly["ytd_net_sales"] = monthly.groupby("year")["net_sales"].cumsum().round(2)
    return monthly[["month", "orders", "net_sales", "ytd_net_sales"]]


def region_category_pivot(
    orders: pd.DataFrame,
    order_items: pd.DataFrame,
    products: pd.DataFrame,
    stores: pd.DataFrame,
) -> pd.DataFrame:
    """Pivot of completed net_amount by region (rows) and category (columns)."""
    completed = orders[orders["status"] == "completed"][["order_id", "store_id"]]
    merged = (
        completed.merge(stores[["store_id", "region"]], on="store_id", how="left")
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


def top_products(
    orders: pd.DataFrame,
    order_items: pd.DataFrame,
    products: pd.DataFrame,
    n: int = 10,
) -> pd.DataFrame:
    """Top n products by completed net_amount."""
    completed_ids = orders[orders["status"] == "completed"][["order_id"]]
    lines = completed_ids.merge(
        order_items[["order_id", "product_id", "quantity", "net_amount"]],
        on="order_id",
        how="inner",
    )
    summary = (
        lines.groupby("product_id", as_index=False)
        .agg(units=("quantity", "sum"), net_sales=("net_amount", "sum"))
        .merge(
            products[["product_id", "product_name", "category"]],
            on="product_id",
            how="left",
        )
        .sort_values(["net_sales", "product_id"], ascending=[False, True])
        .head(n)
        .reset_index(drop=True)
    )
    summary["net_sales"] = summary["net_sales"].round(2)
    return summary[["product_id", "product_name", "category", "units", "net_sales"]]


def build_report(
    orders: pd.DataFrame,
    order_items: pd.DataFrame,
    products: pd.DataFrame,
    stores: pd.DataFrame,
    out_path: Path | str,
) -> Path:
    """Write a formatted 4-sheet Harbor Goods Excel report with a line chart."""
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    summary_kpis = kpis(orders)
    monthly_df = sales_by_month(orders)
    pivot_df = region_category_pivot(orders, order_items, products, stores).reset_index()
    top_df = top_products(orders, order_items, products, n=10)

    kpi_df = pd.DataFrame(
        [
            {"Metric": "Completed Orders", "Value": summary_kpis["orders"]},
            {"Metric": "Net Sales ($)", "Value": summary_kpis["net_sales"]},
            {"Metric": "Average Order Value ($)", "Value": summary_kpis["aov"]},
            {"Metric": "Cancel Rate (%)", "Value": summary_kpis["cancel_rate"]},
        ]
    )

    with pd.ExcelWriter(out, engine="xlsxwriter") as writer:
        workbook = writer.book
        header_fmt = workbook.add_format(
            {"bold": True, "bg_color": "#1F4E78", "font_color": "#FFFFFF", "border": 1}
        )
        currency_fmt = workbook.add_format({"num_format": "$#,##0.00"})
        int_fmt = workbook.add_format({"num_format": "#,##0"})

        def _write_sheet(
            df: pd.DataFrame, sheet_name: str, currency_cols: set[str], int_cols: set[str]
        ):
            df.to_excel(writer, sheet_name=sheet_name, index=False, startrow=1, header=False)
            ws = writer.sheets[sheet_name]
            for col_idx, col_name in enumerate(df.columns):
                ws.write(0, col_idx, col_name, header_fmt)
                col_width = max(len(str(col_name)) + 4, 14)
                if col_name in currency_cols:
                    ws.set_column(col_idx, col_idx, col_width, currency_fmt)
                elif col_name in int_cols:
                    ws.set_column(col_idx, col_idx, col_width, int_fmt)
                else:
                    ws.set_column(col_idx, col_idx, col_width)
            ws.freeze_panes(1, 0)
            return ws

        _write_sheet(kpi_df, "Summary", set(), set())
        ws_month = _write_sheet(
            monthly_df, "Sales by Month", {"net_sales", "ytd_net_sales"}, {"orders"}
        )
        pivot_currency = set(pivot_df.columns) - {"region"}
        _write_sheet(pivot_df, "Region x Category", pivot_currency, set())
        _write_sheet(top_df, "Top 10 Products", {"net_sales"}, {"units"})

        # Add a native Excel line chart on the Sales by Month sheet
        if not monthly_df.empty:
            last_row = len(monthly_df)
            chart = workbook.add_chart({"type": "line"})
            chart.add_series(
                {
                    "name": ["Sales by Month", 0, 2],
                    "categories": ["Sales by Month", 1, 0, last_row, 0],
                    "values": ["Sales by Month", 1, 2, last_row, 2],
                }
            )
            chart.set_title({"name": "Monthly Net Sales"})
            chart.set_x_axis({"name": "Month"})
            chart.set_y_axis({"name": "Net Sales ($)"})
            ws_month.insert_chart("F2", chart)

    return out
