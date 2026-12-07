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
    L.header("102.16")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## From notebook to interactive app

    Analysts often build a great notebook, then get asked: *"Can my manager filter this by channel and date without
    editing code?"* That is what an **interactive data app** is for.

    Because marimo is **reactive** (changing a widget automatically re-runs only the cells that depend on it), any
    marimo notebook is already an app. Run it in app mode from the terminal:

    ```bash
    uv run marimo run courses/102-data/16_interactive_apps/lesson.py
    ```

    In app mode, the code is hidden and the user only sees your markdown, controls, KPIs, and charts.
    """)
    return


@app.cell
def _(data):
    orders = data.load("orders", size="small")
    stores = data.load("stores", size="small")
    completed = orders[orders["status"] == "completed"].merge(
        stores[["store_id", "store_name", "region"]], on="store_id", how="left"
    )
    print(
        f"Loaded {len(completed):,} completed orders across {completed['channel'].nunique()} channels."
    )
    return (completed,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 1 · Pure functions behind the UI

    The best way to structure any data app (marimo, Streamlit, or FastAPI/Flask) is to keep the **business logic in
    pure functions** — functions that take DataFrames and plain Python values, and return DataFrames or dicts with
    no UI code inside. That makes the logic easy to test with `pytest` and reuse across apps.
    """)
    return


@app.cell
def _(pd):
    def filter_orders(df, channels, start, end):
        dates = pd.to_datetime(df["order_date"])
        mask = (
            (df["status"] == "completed")
            & (df["channel"].isin(channels))
            & (dates >= pd.Timestamp(start))
            & (dates <= pd.Timestamp(end))
        )
        return df.loc[mask].copy()

    def kpi_cards(df):
        count = len(df)
        if count == 0:
            return {"orders": 0, "net_sales": 0.0, "avg_order": 0.0}
        total = float(df["net_sales"].sum())
        return {
            "orders": count,
            "net_sales": round(total, 2),
            "avg_order": round(total / count, 2),
        }

    def top_stores(df, n=5):
        return (
            df.groupby("store_id", as_index=False)
            .agg(orders=("order_id", "count"), net_sales=("net_sales", "sum"))
            .assign(net_sales=lambda d: d["net_sales"].round(2))
            .sort_values("net_sales", ascending=False)
            .head(n)
            .reset_index(drop=True)
        )

    return filter_orders, kpi_cards, top_stores


@app.cell
def _(mo):
    mo.md(r"""
    ## 2 · Mini Harbor sales explorer (marimo UI)

    marimo ships with interactive widgets under `mo.ui`: `multiselect`, `date_range`, `slider`, `dropdown`, and
    `table`. Put the widgets in one cell, and read `.value` in downstream cells.
    """)
    return


@app.cell
def _(completed, mo):
    all_channels = sorted(completed["channel"].unique().tolist())
    min_date = completed["order_date"].min().date()
    max_date = completed["order_date"].max().date()

    channel_picker = mo.ui.multiselect(
        options=all_channels,
        value=all_channels,
        label="Channels",
    )
    date_picker = mo.ui.date_range(
        start=min_date,
        stop=max_date,
        value=(min_date, max_date),
        label="Order date range",
    )
    top_n_slider = mo.ui.slider(start=3, stop=12, value=5, label="Top N stores")

    mo.hstack([channel_picker, date_picker, top_n_slider], justify="start", gap=2)
    return channel_picker, date_picker, top_n_slider


@app.cell
def _(channel_picker, completed, date_picker, filter_orders, kpi_cards, mo):
    start_dt, end_dt = date_picker.value
    filtered = filter_orders(completed, channel_picker.value, start_dt, end_dt)
    kpis = kpi_cards(filtered)

    mo.hstack(
        [
            mo.stat(label="Completed orders", value=f"{kpis['orders']:,}"),
            mo.stat(label="Net sales", value=f"${kpis['net_sales']:,.2f}"),
            mo.stat(label="Avg order value", value=f"${kpis['avg_order']:,.2f}"),
        ],
        justify="start",
        gap=2,
    )
    return (filtered,)


@app.cell
def _(filtered, mo, px):
    if filtered.empty:
        _out = mo.md("_No orders match the current filters._")
    else:
        _monthly = filtered.set_index("order_date")["net_sales"].resample("MS").sum().reset_index()
        _out = px.line(
            _monthly,
            x="order_date",
            y="net_sales",
            title="Monthly net sales (filtered)",
            labels={"order_date": "Month", "net_sales": "Net sales ($)"},
        )
    _out
    return


@app.cell
def _(filtered, mo, top_n_slider, top_stores):
    ranked = top_stores(filtered, n=top_n_slider.value)
    store_table = mo.ui.table(ranked, selection="single", label="Select a store row")
    store_table
    return (store_table,)


@app.cell
def _(mo, store_table):
    selected = store_table.value
    if len(selected) == 0:
        _msg = mo.md("_Click any row in the table above to inspect that store._")
    else:
        _row = selected.iloc[0]
        _msg = mo.md(
            f"Selected store **{_row['store_id']}**: **{_row['orders']:,}** orders, "
            f"**${_row['net_sales']:,.2f}** net sales."
        )
    _msg
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 3 · Streamlit equivalent (code only)

    **Streamlit** is another popular Python app framework. Unlike marimo's reactive DAG, Streamlit re-runs the entire
    script from top to bottom on every widget click and uses `@st.cache_data` to avoid reloading files.

    Streamlit is not installed in this course environment, so here is the exact same explorer written for Streamlit:

    ```python
    # app.py — run with: streamlit run app.py
    import streamlit as st
    from pyclass import data
    from exercises import filter_orders, kpi_cards, top_n_table

    @st.cache_data
    def load_orders():
        return data.load("orders", size="small")

    orders = load_orders()
    channels = st.multiselect("Channels", sorted(orders["channel"].unique()), default=["web", "store"])
    start, end = st.date_input("Date range", [orders["order_date"].min(), orders["order_date"].max()])

    filtered = filter_orders(orders, channels, start, end)
    kpis = kpi_cards(filtered)

    c1, c2, c3 = st.columns(3)
    c1.metric("Orders", f"{kpis['orders']:,}")
    c2.metric("Net sales", f"${kpis['net_sales']:,.2f}")
    c3.metric("Avg order", f"${kpis['avg_order']:,.2f}")
    st.dataframe(top_n_table(filtered, 5))
    ```

    Notice how the pure functions (`filter_orders`, `kpi_cards`, `top_n_table`) are **identical** in both frameworks.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 4 · Legacy web frameworks: Flask

    Before marimo and Streamlit, Python teams built internal tools with **Flask** — a minimal web server where you
    write HTTP routes (`@app.route(...)`) and HTML templates (Jinja2) by hand. Flask is still widely used for custom
    web apps, though **FastAPI** (covered in 102.12) is now preferred for JSON APIs.

    Here is the classic Flask form pattern (ported from our legacy `102/WebDevelopment/Flask/app.py`):

    ```python
    from flask import Flask, render_template, redirect, url_for, request

    app = Flask(__name__)

    @app.route("/postData", methods=["GET", "POST"])
    def post_data():
        if request.method == "POST":
            email = request.form["email"]
            return redirect(url_for("success", name=email))
        return render_template("post_data.html")

    @app.route("/success/<name>")
    def success(name):
        return f"Welcome {name}"
    ```

    For data apps, marimo and Streamlit save you from writing HTML forms, CSS, and JavaScript by hand.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 5 · Deploying data apps

    Once your app works locally, how do teammates use it?

    | Option | Best for |
    |---|---|
    | `marimo run app.py` on an internal VM or Docker container | Internal BI tools with private data |
    | `marimo export html-wasm` | Static, serverless sharing (runs in the browser via Pyodide) |
    | Databricks Apps / Posit Connect / Streamlit Community Cloud | Managed hosting with SSO authentication |
    """)
    return


@app.cell
def _(L):
    q = L.quiz(
        "Why should you keep filtering and KPI calculations in pure functions separate from UI widgets?",
        [
            "Because marimo forbids pandas inside cells with widgets",
            "So the business logic can be unit-tested with pytest and reused in any UI framework",
            "Because pure functions run 10x faster in Python",
        ],
        answer="So the business logic can be unit-tested with pytest and reused in any UI framework",
        why="Separating logic from UI lets you test edge cases (like empty filters) without clicking buttons, and swap UIs easily.",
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
                "Reading widget.value in the same cell where you create the widget",
                "create the widget in one cell and read `.value` in a downstream cell",
            ),
            (
                "Dividing by zero or returning NaN when a filter matches 0 rows",
                "handle `len(df) == 0` explicitly and return zeros",
            ),
            (
                "Mutating the loaded DataFrame in place when filtering",
                "always return a new filtered copy (`.copy()`)",
            ),
            (
                "Reloading CSVs on every widget change",
                "load data once in an upstream cell (marimo) or `@st.cache_data` (Streamlit)",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("102.16")
    return


if __name__ == "__main__":
    app.run()
