import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import pandas as pd
    import plotly.express as px

    from pyclass import data
    from pyclass import lesson as L

    return L, data, mo, pd, px


@app.cell
def _(L):
    L.header("102.03")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## The question every business asks

    *"How are we doing, compared to last year, broken down by …?"* Answering it takes four tools:

    | Tool | pandas | Answers |
    |---|---|---|
    | **group & aggregate** | `df.groupby(keys).agg(...)` | totals and averages per region, month, category |
    | **pivot** | `df.pivot_table(index, columns, values)` | a cross-tab: months down, regions across |
    | **rolling window** | `s.rolling(7).mean()` | smooth daily noise into a trend |
    | **period-over-period** | `s.pct_change(12)` / `shift` | month-over-month and year-over-year growth |

    We use the **small** dataset here (8,000 orders over four years). The first run generates it, which takes a few seconds.
    """)
    return


@app.cell
def _(data):
    orders = data.load("orders", size="small")
    stores = data.load("stores", size="small")
    completed = orders[orders["status"] == "completed"].merge(
        stores[["store_id", "region"]], on="store_id"
    )
    completed[["order_id", "order_date", "channel", "region", "net_sales"]].head()
    return (completed,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 1 · Group and aggregate

    `groupby` splits the rows into groups, runs a calculation on each, and combines the results. Use **named
    aggregation** (`new_name=(column, function)`) so the output columns have clear names.
    """)
    return


@app.cell
def _(completed):
    by_region = (
        completed.groupby("region")
        .agg(
            orders=("order_id", "count"),
            net_sales=("net_sales", "sum"),
            avg_order=("net_sales", "mean"),
        )
        .sort_values("net_sales", ascending=False)
        .round(2)
    )
    by_region
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 2 · Monthly totals with `resample`

    For time-based groups, set the date as the index and use `resample("MS")` ("month start"). Unlike `groupby`,
    `resample` creates a row for **every** month, including any month with no sales. You can't compare months
    that are missing from the table.
    """)
    return


@app.cell
def _(completed):
    monthly = (
        completed.set_index("order_date")["net_sales"].resample("MS").sum().rename("net_sales")
    )
    monthly.tail()
    return (monthly,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 3 · Pivot: months × channel

    `pivot_table` is groupby + reshape in one step. `fill_value=0` turns "no sales" into 0 instead of NaN.
    """)
    return


@app.cell
def _(completed, pd):
    pivot = completed.pivot_table(
        index=pd.Grouper(key="order_date", freq="YS"),
        columns="channel",
        values="net_sales",
        aggfunc="sum",
        fill_value=0,
    ).round(0)
    pivot.index = pivot.index.year
    pivot["online_share_%"] = (
        (pivot["web"] + pivot["mobile_app"]) / pivot.sum(axis=1) * 100
    ).round(1)
    pivot
    return


@app.cell
def _(mo):
    mo.md(r"""
    Online share grows every year. That is a real trend built into Harbor Goods. Next, a **rolling window**
    smooths day-to-day noise so a trend like that is visible on a chart. Pick a window size:
    """)
    return


@app.cell
def _(mo):
    window = mo.ui.dropdown(
        options={"7 days": 7, "28 days": 28, "91 days": 91}, value="28 days", label="Rolling window"
    )
    window
    return (window,)


@app.cell
def _(completed, px, window):
    daily = completed.set_index("order_date")["net_sales"].resample("D").sum().to_frame("daily")
    daily["rolling"] = daily["daily"].rolling(window.value, min_periods=1).mean()
    fig = px.line(
        daily.reset_index(),
        x="order_date",
        y=["daily", "rolling"],
        title="Daily net sales vs rolling mean",
    )
    fig.update_traces(selector={"name": "daily"}, opacity=0.3)
    fig
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 4 · Year-over-year growth

    Retail is seasonal: December always beats February. So compare each month with **the same month last year**.
    For a monthly series that is 12 rows back: `monthly.pct_change(12)`, or more explicitly
    `monthly / monthly.shift(12) - 1`.
    """)
    return


@app.cell
def _(monthly):
    yoy = monthly.to_frame()
    yoy["last_year"] = monthly.shift(12)
    yoy["yoy_%"] = (monthly.pct_change(12) * 100).round(1)
    yoy.dropna().tail(12)
    return


@app.cell
def _(L):
    L.callout(
        "Warning",
        "`pct_change(12)` counts **rows**, not months. It is only correct if every month is present and the rows are "
        "sorted. That is one reason to build monthly series with `resample`, which never skips a month.",
    )
    return


@app.cell
def _(L):
    q = L.quiz(
        "Your monthly sales series is missing March 2024 (no rows). What does pct_change(12) compare April 2025 to?",
        ["April 2024", "March 2024", "May 2024"],
        answer="May 2024",
        why="With one row missing, 12 rows back lands one month too late. Resample first so every month exists.",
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
            ("Summing cancelled orders", "filter `status == 'completed'` before measuring sales"),
            (
                "`groupby(...).sum()` on the whole frame",
                "aggregate named columns: `.agg(net_sales=('net_sales','sum'))`",
            ),
            (
                "Comparing December to November and calling it growth",
                "use year-over-year for seasonal businesses",
            ),
            (
                "`pct_change(12)` on a series with gaps",
                "`resample('MS')` first so every month has a row",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("102.03")
    return


if __name__ == "__main__":
    app.run()
