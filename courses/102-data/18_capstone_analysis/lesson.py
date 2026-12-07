import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import tempfile
    from pathlib import Path

    import marimo as mo
    import numpy as np
    import pandas as pd
    import plotly.express as px

    from pyclass import data
    from pyclass import lesson as L

    return L, Path, data, mo, np, pd, px, tempfile


@app.cell
def _(L):
    L.header("102.18")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## The brief

    > *"The VP of Retail wants to review how the Northeast performed against target in 2025 Q4 — which months drove the gap, how categories moved YoY, and what to expect in 2026 Q1."*

    This capstone puts the whole 102 track together in one pipeline:

    1. **Load** the messy `raw` extract (8,000 orders, `size="small"`).
    2. **Clean** duplicate rows, mixed date formats, and currency strings.
    3. **Validate** business rules before trusting any number.
    4. **Compare** actual net sales against `sales_targets` by region and month.
    5. **Drill down** into 2025 Q4 (descriptive monthly breakdown of the gap, plus a separate category YoY view).
    6. **Forecast** 2026 Q1 with a linear trend baseline (and compare against a seasonal extension).
    7. **Deliver** a markdown executive brief and a multi-sheet Excel workbook.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 1 · Load the raw extract

    Real analysis starts with raw exports, not pre-cleaned tables. Notice `order_date` and `order_total` come in as
    text because a few rows have mixed formats (`MM/DD/YYYY`, `$1,234.50`), and about 1% of rows are exact duplicates.
    """)
    return


@app.cell
def _(data):
    raw_orders = data.load("orders", size="small", variant="raw")
    stores = data.load("stores", size="small")
    targets = data.load("sales_targets", size="small")
    items = data.load("order_items", size="small")
    products = data.load("products", size="small")

    print(f"raw_orders: {len(raw_orders):,} rows, dtypes:")
    print(raw_orders[["order_id", "order_date", "net_sales", "order_total"]].dtypes)
    return items, products, raw_orders, stores, targets


@app.cell
def _(mo):
    mo.md(r"""
    ## 2 · Clean the raw orders

    Three steps make `orders` analysis-ready without losing valid rows:

    1. Drop duplicate `order_id` rows (keep the first).
    2. Parse `order_date` with `format="mixed"` so ISO, `MM/DD/YYYY`, and `DD-Mon-YYYY` all parse cleanly.
    3. Strip `$` and `,` from `order_total` and convert to `float`.
    """)
    return


@app.cell
def _(pd, raw_orders):
    clean_orders = raw_orders.drop_duplicates(subset=["order_id"], keep="first").copy()
    clean_orders["order_date"] = pd.to_datetime(clean_orders["order_date"], format="mixed")
    clean_orders["order_total"] = (
        clean_orders["order_total"].astype(str).str.replace(r"[$,]", "", regex=True).astype(float)
    )
    print(
        f"Cleaned: {len(raw_orders):,} -> {len(clean_orders):,} rows ({len(raw_orders) - len(clean_orders)} duplicates removed)"
    )
    return (clean_orders,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 3 · Validate before you analyse

    A **data validation gate** checks assumptions before you compute a single KPI. If any check fails, you stop and
    fix the pipeline instead of presenting wrong numbers to leadership.
    """)
    return


@app.cell
def _(clean_orders):
    checks = {
        "unique order_id": clean_orders["order_id"].is_unique,
        "no null order_date": bool(clean_orders["order_date"].notna().all()),
        "no null order_total": bool(clean_orders["order_total"].notna().all()),
        "non-negative net_sales": bool((clean_orders["net_sales"] >= 0).all()),
    }
    for _name, _ok in checks.items():
        print(f"  {'PASS' if _ok else 'FAIL'}  {_name}")
    assert all(checks.values()), "validation failed"
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 4 · Actuals vs targets

    Filter to `status == 'completed'`, join `stores` to get `region`, bucket `order_date` to month-start, and join
    to `sales_targets`. Every row now has `actual`, `target`, `variance` (`actual - target`), and `attainment_pct`.
    """)
    return


@app.cell
def _(clean_orders, np, pd, stores, targets):
    done = clean_orders[clean_orders["status"] == "completed"].merge(
        stores[["store_id", "region"]], on="store_id", how="left"
    )
    done["month"] = done["order_date"].dt.to_period("M").dt.to_timestamp()
    actuals = (
        done.groupby(["month", "region"], as_index=False)["net_sales"]
        .sum()
        .rename(columns={"net_sales": "actual"})
    )

    tgt = targets.copy()
    tgt["month"] = pd.to_datetime(tgt["month"])
    tgt = tgt.rename(columns={"target_net_sales": "target"})

    avt = tgt.merge(actuals, on=["month", "region"], how="left")
    avt["actual"] = avt["actual"].fillna(0.0).round(2)
    avt["target"] = avt["target"].round(2)
    avt["variance"] = (avt["actual"] - avt["target"]).round(2)
    avt["attainment_pct"] = (avt["actual"] / avt["target"].replace(0, np.nan) * 100).round(1)
    avt = avt[["month", "region", "actual", "target", "variance", "attainment_pct"]]
    avt.tail(12)
    return avt, done


@app.cell
def _(mo):
    mo.md(r"""
    ## 5 · Interactive drill-down: 2025 Q4 by region

    Pick a region below to inspect its 2025 Q4 monthly performance against target.
    """)
    return


@app.cell
def _(avt, mo):
    regions = sorted(avt["region"].unique().tolist())
    region_picker = mo.ui.dropdown(
        options=regions,
        value="Northeast" if "Northeast" in regions else regions[0],
        label="Region",
    )
    region_picker
    return (region_picker,)


@app.cell
def _(avt, px, region_picker):
    q4 = avt[(avt["month"] >= "2025-10-01") & (avt["month"] <= "2025-12-01")]
    q4_region = q4[q4["region"] == region_picker.value]
    fig_q4 = px.bar(
        q4_region.melt(
            id_vars=["month"], value_vars=["actual", "target"], var_name="series", value_name="usd"
        ),
        x="month",
        y="usd",
        color="series",
        barmode="group",
        title=f"2025 Q4 actual vs target — {region_picker.value}",
    )
    fig_q4
    return (q4,)


@app.cell
def _(q4):
    q4_summary = (
        q4.groupby("region", as_index=False)[["actual", "target", "variance"]]
        .sum()
        .sort_values("variance")
        .round(2)
    )
    q4_summary["attainment_pct"] = (q4_summary["actual"] / q4_summary["target"] * 100).round(1)
    q4_summary
    return (q4_summary,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 6 · Descriptive breakdown: Northeast Q4 by month and category

    Harbor Goods generates each **month × region** target by multiplying that month's realized sales by a
    random factor between 0.93 and 1.08, then rounding to the nearest $100. These are not independent goals.
    The breakdown describes the differences; it cannot explain what caused them.

    1. Reconcile the Q4 target gap by **month**: the three monthly variances add up to the quarter's variance.
    2. Separately, compare Northeast 2025 Q4 vs 2024 Q4 sales by **category** to see which product lines grew
       or lagged year over year (YoY). Without category targets, this is not a breakdown of the target gap.
    """)
    return


@app.cell
def _(done, items, products, q4):
    ne_q4_months = q4.loc[
        q4["region"].eq("Northeast"), ["month", "actual", "target", "variance"]
    ].sort_values("month")
    print("Northeast 2025 Q4 monthly target gap:")
    print(ne_q4_months.to_string(index=False))
    print(f"Q4 target gap (sum of monthly variances): ${ne_q4_months['variance'].sum():+,.2f}")

    ne = done[done["region"] == "Northeast"].copy()
    ne["year"] = ne["order_date"].dt.year
    ne["quarter"] = ne["order_date"].dt.quarter
    ne_q4 = ne[(ne["quarter"] == 4) & (ne["year"].isin([2024, 2025]))]

    ne_lines = (
        ne_q4[["order_id", "year"]]
        .merge(items[["order_id", "product_id", "net_amount"]], on="order_id")
        .merge(products[["product_id", "category"]], on="product_id")
    )
    cat_yoy = ne_lines.pivot_table(
        index="category", columns="year", values="net_amount", aggfunc="sum", fill_value=0
    ).round(2)
    if 2024 in cat_yoy.columns and 2025 in cat_yoy.columns:
        cat_yoy["delta"] = (cat_yoy[2025] - cat_yoy[2024]).round(2)
        cat_yoy = cat_yoy.sort_values("delta")
    # Year columns are integers; give them text labels so every table viewer can display them.
    cat_yoy.columns = [f"Q4 {c}" if isinstance(c, int) else c for c in cat_yoy.columns]
    cat_yoy
    return (ne_q4_months,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 7 · Forecast 2026 Q1

    Start with the **linear trend baseline** (`np.polyfit(t, y, 1)`, clipped at 0) — this is the exact method
    graded in `quarter_forecast`. As an **optional seasonal extension**, we also compare it against
    *same-quarter last year × recent year-over-year growth* to see how seasonality shifts Q1.
    """)
    return


@app.cell
def _(avt, np, pd):
    ne_monthly = avt[avt["region"] == "Northeast"].set_index("month")["actual"].sort_index()
    _n = len(ne_monthly)
    _t = np.arange(_n)
    _slope, _intercept = np.polyfit(_t, ne_monthly.to_numpy(dtype=float), 1)
    _future_t = np.arange(_n, _n + 3)
    _linear_vals = np.clip(_intercept + _slope * _future_t, 0.0, None).round(2)

    last_month = ne_monthly.index.max()
    future_months = pd.date_range(last_month + pd.offsets.MonthBegin(1), periods=3, freq="MS")

    # Optional seasonal extension: same month last year * trailing YoY growth
    yoy_ratio = (ne_monthly / ne_monthly.shift(12)).dropna()
    growth_factor = float(yoy_ratio.tail(12).mean()) if len(yoy_ratio) else 1.0
    if not np.isfinite(growth_factor):
        growth_factor = 1.0
    base_values = [
        float(ne_monthly.get(m - pd.DateOffset(years=1), ne_monthly.mean())) for m in future_months
    ]
    _seasonal_vals = [round(v * growth_factor, 2) for v in base_values]

    forecast_df = pd.DataFrame(
        {
            "month": future_months,
            "forecast": _linear_vals,
            "seasonal_extension": _seasonal_vals,
        }
    )
    print(
        f"Linear trend slope: {_slope:+.2f}/month | "
        f"Seasonal extension YoY factor: {growth_factor:.3f} ({(growth_factor - 1) * 100:+.1f}%)"
    )
    forecast_df
    return (forecast_df,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 8 · Write the deliverables (Markdown brief + Excel workbook)

    Executives rarely open a notebook. They read a one-page **Markdown/PDF brief** and inspect an **Excel workbook**
    with clean tabs. We write both into a temporary folder so the repo stays clean.
    """)
    return


@app.cell
def _(Path, avt, forecast_df, ne_q4_months, pd, q4_summary, tempfile):
    ne_row = q4_summary[q4_summary["region"] == "Northeast"].iloc[0]
    q1_total = float(forecast_df["forecast"].sum())

    with tempfile.TemporaryDirectory() as _tmp:
        out_dir = Path(_tmp)
        md_path = out_dir / "findings.md"
        xlsx_path = out_dir / "harbor_2025_q4_review.xlsx"

        _month_gaps = ", ".join(
            f"{row.month:%b}: ${row.variance:+,.2f}" for row in ne_q4_months.itertuples()
        )
        md_text = (
            "# Harbor Goods — 2025 Q4 Northeast Review\n\n"
            f"- **Actual net sales:** ${ne_row['actual']:,.2f}\n"
            f"- **Target net sales:** ${ne_row['target']:,.2f}\n"
            f"- **Gap:** ${ne_row['variance']:+,.2f} ({ne_row['attainment_pct']:.1f}% of target)\n"
            f"- **Monthly contributions to the gap:** {_month_gaps}\n"
            "- Targets are synthetic; the gap is descriptive, not causal.\n"
            f"- **2026 Q1 forecast (Northeast, linear trend):** ${q1_total:,.2f}\n"
        )
        md_path.write_text(md_text, encoding="utf-8")

        with pd.ExcelWriter(xlsx_path, engine="openpyxl") as writer:
            q4_summary.to_excel(writer, sheet_name="Q4_Summary", index=False)
            avt.to_excel(writer, sheet_name="Monthly_Actual_vs_Target", index=False)
            forecast_df[["month", "forecast"]].to_excel(
                writer, sheet_name="2026_Q1_Linear_Forecast", index=False
            )

        print(f"Wrote {md_path.name} ({md_path.stat().st_size} bytes)")
        print(f"Wrote {xlsx_path.name} ({xlsx_path.stat().st_size:,} bytes)")
        print("\n--- findings.md ---\n" + md_path.read_text(encoding="utf-8"))
    return


@app.cell
def _(L):
    q = L.quiz(
        "Why should you validate the cleaned DataFrame before joining to sales_targets?",
        [
            "Validation makes pandas run faster",
            "Duplicate order_ids or unparsed dates silently corrupt totals without raising an error",
            "sales_targets cannot be merged unless you call assert first",
        ],
        answer="Duplicate order_ids or unparsed dates silently corrupt totals without raising an error",
        why="Silent data bugs are the hardest to catch. A small assertion gate catches them before they reach a chart or executive brief.",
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
                "Dropping rows with mixed dates via `errors='coerce'`",
                "use `pd.to_datetime(..., format='mixed')` so valid US/EU dates are kept",
            ),
            (
                "Including cancelled orders in actuals",
                "always filter `status == 'completed'` before comparing to `sales_targets`",
            ),
            (
                "Writing deliverables directly into the repo root",
                "write to a dedicated output folder or `tempfile.TemporaryDirectory()` during development",
            ),
            (
                "Forecasting Q1 by averaging Q4",
                "use the linear trend as a baseline and compare it with a seasonal method",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("102.18")
    return


if __name__ == "__main__":
    app.run()
