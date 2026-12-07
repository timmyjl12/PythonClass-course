import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import tempfile
    from pathlib import Path

    import marimo as mo
    import openpyxl
    import pandas as pd

    from pyclass import data
    from pyclass import lesson as L

    return L, Path, data, mo, openpyxl, pd, tempfile


@app.cell
def _(L):
    L.header("101.19")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## The capstone brief

    Everything in Track 101 comes together here. Your goal is to build a reusable function
    `build_report(orders, order_items, products, stores, out_path)` that writes a polished,
    four-sheet Excel workbook for Harbor Goods leadership:

    1. **Summary** — headline KPIs (completed orders, net sales, average order value, cancel rate)
    2. **Sales by Month** — monthly completed order count, net sales, and a native Excel line chart
    3. **Region x Category** — a pivot table of completed net sales by store region and product category
    4. **Top 10 Products** — the highest-revenue products with units sold and net sales

    We will follow a clean engineering workflow: **plan -> build each piece as a pure function ->
    test it -> assemble the workbook**.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Step 1: Load the four Harbor Goods tables

    Notice how the tables connect through shared keys: `orders.store_id -> stores.store_id`,
    `order_items.order_id -> orders.order_id`, and `order_items.product_id -> products.product_id`.
    """)
    return


@app.cell
def _(data):
    orders = data.load("orders")
    order_items = data.load("order_items")
    products = data.load("products")
    stores = data.load("stores")
    for _name, _df in [
        ("orders", orders),
        ("order_items", order_items),
        ("products", products),
        ("stores", stores),
    ]:
        print(f"{_name:12s} {len(_df):>5} rows x {len(_df.columns)} cols")
    return order_items, orders, products, stores


@app.cell
def _(mo):
    mo.md(r"""
    ## Step 2: Headline KPIs

    Before computing revenue metrics, decide what counts as a sale. Cancelled orders did not bring in
    revenue, so `orders`, `net_sales`, and `aov` (average order value) use **completed** orders only,
    while `cancel_rate` divides cancelled orders by *all* orders.
    """)
    return


@app.cell
def _(orders):
    def compute_kpis(df):
        total_rows = len(df)
        completed = df[df["status"] == "completed"]
        cancelled = df[df["status"] == "cancelled"]
        order_count = len(completed)
        net_sales = round(float(completed["net_sales"].sum()), 2)
        aov = round(net_sales / order_count, 2) if order_count else 0.0
        cancel_rate = round(len(cancelled) / total_rows * 100, 1) if total_rows else 0.0
        return {
            "orders": order_count,
            "net_sales": net_sales,
            "aov": aov,
            "cancel_rate": cancel_rate,
        }

    summary_kpis = compute_kpis(orders)
    for _k, _v in summary_kpis.items():
        print(f"{_k:12s}: {_v}")
    return compute_kpis, summary_kpis


@app.cell
def _(mo):
    mo.md(r"""
    ## Step 3: Sales by Month (plus a YTD check)

    Grouping completed orders by `YYYY-MM` gives the monthly trend. You can also compute a running
    year-to-date (`ytd_net_sales`) column with `.groupby(year).cumsum()`—a classic finance pattern.
    """)
    return


@app.cell
def _(orders, pd):
    def compute_sales_by_month(df):
        completed = df[df["status"] == "completed"].copy()
        completed["month"] = pd.to_datetime(completed["order_date"]).dt.strftime("%Y-%m")
        out = (
            completed.groupby("month", as_index=False)
            .agg(orders=("order_id", "count"), net_sales=("net_sales", "sum"))
            .sort_values("month")
            .reset_index(drop=True)
        )
        out["net_sales"] = out["net_sales"].round(2)
        return out

    monthly = compute_sales_by_month(orders)
    _with_ytd = monthly.assign(
        year=monthly["month"].str.slice(0, 4),
        ytd_net_sales=lambda d: (
            d.groupby(d["month"].str.slice(0, 4))["net_sales"].cumsum().round(2)
        ),
    )
    print(_with_ytd.head(8).to_string(index=False))
    return compute_sales_by_month, monthly


@app.cell
def _(mo):
    mo.md(r"""
    ## Step 4: Region x Category pivot

    To see which product categories sell best in each region, we join four tables:
    completed `orders` -> `order_items` -> `products` (for `category`) and `stores` (for `region`),
    then pivot with `region` as rows and `category` as columns.
    """)
    return


@app.cell
def _(order_items, orders, products, stores):
    def compute_region_category_pivot(ord_df, items_df, prod_df, store_df):
        completed = ord_df[ord_df["status"] == "completed"][["order_id", "store_id"]]
        joined = (
            items_df.merge(completed, on="order_id", how="inner")
            .merge(prod_df[["product_id", "category"]], on="product_id", how="left")
            .merge(store_df[["store_id", "region"]], on="store_id", how="left")
        )
        pivot = joined.pivot_table(
            index="region",
            columns="category",
            values="net_amount",
            aggfunc="sum",
            fill_value=0.0,
        ).round(2)
        pivot.columns.name = None
        return pivot.sort_index()

    rc_pivot = compute_region_category_pivot(orders, order_items, products, stores)
    print(rc_pivot.to_string())
    return compute_region_category_pivot, rc_pivot


@app.cell
def _(mo):
    mo.md(r"""
    ## Step 5: Top N products (interactive)

    Drag the slider to preview the Top N products table that will go on the fourth sheet.
    """)
    return


@app.cell
def _(mo):
    top_n_slider = mo.ui.slider(3, 15, value=10, label="Top N products", show_value=True)
    top_n_slider
    return (top_n_slider,)


@app.cell
def _(order_items, orders, products, top_n_slider):
    def compute_top_products(ord_df, items_df, prod_df, n=10):
        completed_ids = ord_df.loc[ord_df["status"] == "completed", "order_id"]
        joined = items_df[items_df["order_id"].isin(completed_ids)].merge(
            prod_df[["product_id", "product_name", "category"]],
            on="product_id",
            how="left",
        )
        grouped = (
            joined.groupby(["product_id", "product_name", "category"], as_index=False)
            .agg(units=("quantity", "sum"), net_sales=("net_amount", "sum"))
            .sort_values(["net_sales", "product_id"], ascending=[False, True])
            .head(n)
            .reset_index(drop=True)
        )
        grouped["net_sales"] = grouped["net_sales"].round(2)
        return grouped

    top_prods = compute_top_products(orders, order_items, products, n=top_n_slider.value)
    print(top_prods.to_string(index=False))
    return compute_top_products, top_prods


@app.cell
def _(mo):
    mo.md(r"""
    ## Step 6: Formatting & native Excel chart with `xlsxwriter`

    `pd.ExcelWriter(path, engine="xlsxwriter")` lets pandas write DataFrames to sheets while giving
    you full access to the underlying `workbook` and `worksheet` objects for:

    - **Bold headers** with a fill color
    - **Number formats** (`$#,##0.00`, `#,##0`, `0.0%`)
    - **Column widths** so numbers never turn into `###`
    - **Freeze panes** (`worksheet.freeze_panes(1, 0)`) so headers stay visible when scrolling
    - **Native Excel charts** (`workbook.add_chart({"type": "line"})`)
    """)
    return


@app.cell
def _(L):
    L.callout(
        "Tip",
        "Always write temporary files inside `tempfile.TemporaryDirectory()` (or pytest's `tmp_path`) "
        "when testing so you never clutter the repository with generated `.xlsx` files.",
    )
    return


@app.cell
def _(
    Path,
    compute_kpis,
    compute_region_category_pivot,
    compute_sales_by_month,
    compute_top_products,
    openpyxl,
    order_items,
    orders,
    pd,
    products,
    stores,
    tempfile,
):
    with tempfile.TemporaryDirectory() as _tmp:
        _out = Path(_tmp) / "harbor_monthly_report.xlsx"
        _k = compute_kpis(orders)
        _m = compute_sales_by_month(orders)
        _rc = compute_region_category_pivot(orders, order_items, products, stores)
        _tp = compute_top_products(orders, order_items, products, n=10)

        with pd.ExcelWriter(_out, engine="xlsxwriter") as _writer:
            _wb = _writer.book
            _hdr = _wb.add_format({"bold": True, "bg_color": "#1F4E78", "font_color": "#FFFFFF"})
            _money = _wb.add_format({"num_format": "$#,##0.00"})
            _int_fmt = _wb.add_format({"num_format": "#,##0"})
            _pct = _wb.add_format({"num_format": "0.0%"})

            # 1. Summary
            _ws = _wb.add_worksheet("Summary")
            _ws.write_row(0, 0, ["Metric", "Value"], _hdr)
            _ws.write(1, 0, "Completed Orders")
            _ws.write(1, 1, _k["orders"], _int_fmt)
            _ws.write(2, 0, "Net Sales")
            _ws.write(2, 1, _k["net_sales"], _money)
            _ws.write(3, 0, "Average Order Value")
            _ws.write(3, 1, _k["aov"], _money)
            _ws.write(4, 0, "Cancel Rate")
            _ws.write(4, 1, _k["cancel_rate"], _pct)
            _ws.set_column(0, 0, 24)
            _ws.set_column(1, 1, 16)
            _ws.freeze_panes(1, 0)

            # 2. Sales by Month + line chart
            _m.to_excel(_writer, sheet_name="Sales by Month", index=False)
            _ws_m = _writer.sheets["Sales by Month"]
            for _col, _name in enumerate(_m.columns):
                _ws_m.write(0, _col, _name, _hdr)
            _ws_m.set_column(0, 0, 12)
            _ws_m.set_column(1, 1, 12, _int_fmt)
            _ws_m.set_column(2, 2, 16, _money)
            _ws_m.freeze_panes(1, 0)
            _chart = _wb.add_chart({"type": "line"})
            _chart.add_series(
                {
                    "name": "Net Sales",
                    "categories": ["Sales by Month", 1, 0, len(_m), 0],
                    "values": ["Sales by Month", 1, 2, len(_m), 2],
                }
            )
            _chart.set_title({"name": "Monthly Net Sales"})
            _ws_m.insert_chart("E2", _chart)

            # 3. Region x Category
            _rc_reset = _rc.reset_index()
            _rc_reset.to_excel(_writer, sheet_name="Region x Category", index=False)
            _ws_rc = _writer.sheets["Region x Category"]
            for _col, _name in enumerate(_rc_reset.columns):
                _ws_rc.write(0, _col, _name, _hdr)
            _ws_rc.set_column(0, 0, 16)
            _ws_rc.set_column(1, len(_rc_reset.columns) - 1, 16, _money)
            _ws_rc.freeze_panes(1, 0)

            # 4. Top 10 Products
            _tp.to_excel(_writer, sheet_name="Top 10 Products", index=False)
            _ws_tp = _writer.sheets["Top 10 Products"]
            for _col, _name in enumerate(_tp.columns):
                _ws_tp.write(0, _col, _name, _hdr)
            _ws_tp.set_column(0, 0, 12)
            _ws_tp.set_column(1, 1, 30)
            _ws_tp.set_column(2, 2, 18)
            _ws_tp.set_column(3, 3, 10, _int_fmt)
            _ws_tp.set_column(4, 4, 16, _money)
            _ws_tp.freeze_panes(1, 0)

        # Verify with openpyxl
        _check = openpyxl.load_workbook(_out)
        print("Sheets:", _check.sheetnames)
        print("Charts on Sales by Month:", len(_check["Sales by Month"]._charts))
        print("Summary net sales cell:", _check["Summary"]["B3"].value)
    return


@app.cell
def _(L):
    q = L.quiz(
        "Why do we separate `kpis`, `sales_by_month`, `region_category_pivot`, and `top_products` from `build_report`?",
        [
            "Because xlsxwriter only accepts one DataFrame per function",
            "So each calculation can be unit-tested independently before wiring up Excel formatting",
            "Because pandas cannot merge more than two DataFrames in one function",
        ],
        answer="So each calculation can be unit-tested independently before wiring up Excel formatting",
        why="Pure data functions are fast to test and easy to reuse in dashboards, emails, or APIs.",
    )
    q.ui
    return (q,)


@app.cell
def _(q):
    q.feedback()
    return


@app.cell
def _(L):
    L.mistakes(
        [
            (
                "Including cancelled orders in net sales or top products",
                "Filter to `status == 'completed'` first; only `cancel_rate` uses all orders.",
            ),
            (
                "Off-by-one chart ranges in xlsxwriter",
                "Row 0 is the header, so data rows run from `1` to `len(df)` inclusive.",
            ),
            (
                "Forgetting to close the ExcelWriter before reading the file back",
                "Always use `with pd.ExcelWriter(...) as writer:` so the file is flushed and closed on exit.",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("101.19")
    return


if __name__ == "__main__":
    app.run()
