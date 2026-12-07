import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import tempfile
    from pathlib import Path

    import altair as alt
    import matplotlib

    matplotlib.use("Agg")
    import marimo as mo
    import matplotlib.pyplot as plt
    import matplotlib.ticker as mtick
    import pandas as pd
    import plotly.express as px
    import seaborn as sns

    from pyclass import data
    from pyclass import lesson as L

    return L, Path, alt, data, mo, mtick, pd, plt, px, sns, tempfile


@app.cell
def _(L):
    L.header("102.08")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Choosing the right chart

    A good chart answers one question at a glance. Pick the chart type from the question:

    | Question | Chart type | Library |
    |---|---|---|
    | How did sales change over time? | **Line chart** | matplotlib / Plotly Express |
    | Which categories sell the most? | **Horizontal bar chart** | matplotlib / Plotly Express |
    | How are order values spread out? | **Histogram / box plot** | seaborn |
    | How do two numbers relate? | **Scatter plot** | seaborn / Plotly Express |
    | How do regions compare side by side? | **Small multiples** | matplotlib subplots / Plotly facets |

    Python's plotting ecosystem has four main tools:
    - **matplotlib**: the foundation — full control over every tick, label, and export.
    - **seaborn**: statistical charts built on matplotlib with clean defaults.
    - **Plotly Express**: interactive HTML charts with hover tooltips, zoom, and pan (replaces legacy cufflinks).
    - **Altair**: declarative grammar-of-graphics charts (Vega-Lite) — great for concise interactive specs.
    """)
    return


@app.cell
def _(data):
    orders = data.load("orders", size="small")
    stores = data.load("stores", size="small")
    items = data.load("order_items", size="small")
    products = data.load("products", size="small")

    completed = orders[orders["status"] == "completed"].merge(
        stores[["store_id", "region"]], on="store_id"
    )
    monthly = (
        completed.set_index("order_date")["net_sales"].resample("MS").sum().rename("net_sales")
    )
    by_cat = (
        items.merge(products[["product_id", "category"]], on="product_id")
        .groupby("category", as_index=False)["net_amount"]
        .sum()
        .rename(columns={"net_amount": "net_sales"})
        .sort_values("net_sales", ascending=False)
    )
    print(f"Monthly points: {len(monthly)}, Categories: {len(by_cat)}")
    return by_cat, completed, monthly


@app.cell
def _(mo):
    mo.md(r"""
    ## 1 · Matplotlib (`fig, ax`) and currency formatting

    Always use the object-oriented interface: `fig, ax = plt.subplots()`. Avoid `plt.show()` in scripts
    and notebooks run headlessly — display `fig` or save it to disk instead.

    Raw numbers like `150000` are hard to scan. Attach a `FuncFormatter` to format axes as currency.
    """)
    return


@app.cell
def _(monthly, mtick, plt):
    _fmt = mtick.FuncFormatter(lambda x, _pos: f"${x:,.0f}")
    fig_line, _ax = plt.subplots(figsize=(8, 4))
    _ax.plot(monthly.index, monthly.values, color="#0072B2", linewidth=2, marker="o", markersize=4)
    _ax.set_title("Harbor Goods — Monthly Net Sales")
    _ax.set_ylabel("Net Sales ($)")
    _ax.yaxis.set_major_formatter(_fmt)
    _ax.grid(axis="y", alpha=0.3)
    fig_line.tight_layout()
    fig_line
    return (fig_line,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 2 · Bad chart → good chart makeover

    Compare two versions of the same category sales chart:
    - **Before (bad):** vertical bars with colliding labels, unsorted order, rainbow colours, no currency format.
    - **After (good):** horizontal bars sorted largest-first, single colour-blind-safe hue (`#0072B2`),
      direct value labels, and no unnecessary chart junk.
    """)
    return


@app.cell
def _(by_cat, mtick, plt):
    _fig, (_bad, _good) = plt.subplots(1, 2, figsize=(11, 4))

    # Bad: unsorted, vertical, rainbow, no formatting
    _unsorted = by_cat.sort_values("category")
    _bad.bar(
        _unsorted["category"],
        _unsorted["net_sales"],
        color=["red", "lime", "cyan", "yellow", "magenta", "orange"][: len(_unsorted)],
    )
    _bad.set_title("Before: hard to read")

    # Good: sorted horizontal bars, Okabe-Ito blue, formatted axis
    _sorted = by_cat.sort_values("net_sales", ascending=True)
    _good.barh(_sorted["category"], _sorted["net_sales"], color="#0072B2")
    _good.set_title("After: sorted & accessible")
    _good.xaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _p: f"${x:,.0f}"))
    _good.spines[["top", "right"]].set_visible(False)
    _good.grid(axis="x", alpha=0.3)

    _fig.tight_layout()
    _fig
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 3 · Seaborn and accessibility (colour-blind palettes)

    About 8% of men have red-green colour vision deficiency. Never rely on red vs green alone.
    Seaborn's `"colorblind"` palette (based on Okabe-Ito) works for everyone and prints cleanly.
    """)
    return


@app.cell
def _(completed, plt, sns):
    _fig, _ax = plt.subplots(figsize=(8, 4))
    sns.boxplot(
        data=completed[completed["net_sales"] < 500],
        x="channel",
        y="net_sales",
        hue="channel",
        palette="colorblind",
        legend=False,
        ax=_ax,
    )
    _ax.set_title("Order Net Sales Distribution by Channel (orders < $500)")
    _ax.set_ylabel("Net Sales ($)")
    _ax.set_xlabel("Channel")
    _fig.tight_layout()
    _fig
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 4 · Small multiples (facets)

    When you have 4–6 groups, putting every line on one chart creates spaghetti. **Small multiples** give
    each group its own panel with a shared y-axis so you can compare shapes and magnitudes honestly.
    """)
    return


@app.cell
def _(completed, mtick, plt):
    _regions = sorted(completed["region"].unique())
    _cols = 3
    _rows = (len(_regions) + _cols - 1) // _cols
    _fig, _axes = plt.subplots(_rows, _cols, figsize=(11, 3.2 * _rows), sharey=True)
    _axes_flat = _axes.flatten()
    _fmt = mtick.FuncFormatter(lambda x, _p: f"${x:,.0f}")

    for _i, _reg in enumerate(_regions):
        _ax = _axes_flat[_i]
        _s = (
            completed[completed["region"] == _reg]
            .set_index("order_date")["net_sales"]
            .resample("QE")
            .sum()
        )
        _ax.plot(_s.index, _s.values, color="#0072B2", linewidth=2)
        _ax.set_title(_reg)
        _ax.yaxis.set_major_formatter(_fmt)
        _ax.tick_params(axis="x", rotation=30)
        _ax.grid(axis="y", alpha=0.3)

    for _j in range(len(_regions), len(_axes_flat)):
        _axes_flat[_j].set_visible(False)

    _fig.suptitle("Quarterly Net Sales by Region (Small Multiples)", y=1.02)
    _fig.tight_layout()
    _fig
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 5 · Interactive Plotly Express & Altair mention

    **Plotly Express** (`plotly.express as px`) builds interactive charts in one function call. Pick a
    metric and a grouping dimension below to explore Harbor Goods sales interactively.

    *(Note: **Altair** is another great option for interactive charts — e.g.
    `alt.Chart(df).mark_bar().encode(x='net_sales', y='category')`.)*
    """)
    return


@app.cell
def _(mo):
    dim_picker = mo.ui.dropdown(
        options=["region", "channel", "payment_method"],
        value="region",
        label="Group by",
    )
    metric_picker = mo.ui.dropdown(
        options={"Total Net Sales ($)": "sum", "Average Order ($)": "mean", "Order Count": "count"},
        value="Total Net Sales ($)",
        label="Metric",
    )
    mo.hstack([dim_picker, metric_picker])
    return dim_picker, metric_picker


@app.cell
def _(completed, dim_picker, metric_picker, px):
    _dim = dim_picker.value
    _agg = metric_picker.value
    _grouped = (
        completed.groupby(_dim, as_index=False)["net_sales"]
        .agg(_agg)
        .sort_values("net_sales", ascending=True)
    )
    fig_px = px.bar(
        _grouped,
        x="net_sales",
        y=_dim,
        orientation="h",
        title=f"{_agg.title()} of net_sales by {_dim}",
        color_discrete_sequence=["#0072B2"],
    )
    if _agg != "count":
        fig_px.update_layout(xaxis_tickprefix="$", xaxis_tickformat=",.0f")
    fig_px
    return (fig_px,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 6 · Exporting PNG and HTML

    - **Static reports / slides:** `fig.savefig(path, dpi=150, bbox_inches="tight")`
    - **Interactive sharing:** `fig_px.write_html(path, include_plotlyjs="cdn")`

    Always write temporary outputs to a temp directory during tests or demos so you never clutter your repo.
    """)
    return


@app.cell
def _(Path, fig_line, fig_px, plt, tempfile):
    with tempfile.TemporaryDirectory() as _tmp:
        _png = Path(_tmp) / "monthly_sales.png"
        _html = Path(_tmp) / "interactive_bar.html"
        fig_line.savefig(_png, dpi=150, bbox_inches="tight")
        fig_px.write_html(_html, include_plotlyjs="cdn")
        print(f"Saved PNG:  {_png.name} ({_png.stat().st_size:,} bytes)")
        print(f"Saved HTML: {_html.name} ({_html.stat().st_size:,} bytes)")
    plt.close("all")
    return


@app.cell
def _(L):
    q = L.quiz(
        "Which chart is best for comparing 8 product categories with long names?",
        [
            "Horizontal bar chart sorted by value",
            "Pie chart with 8 slices",
            "3D vertical bar chart",
        ],
        answer="Horizontal bar chart sorted by value",
        why="Horizontal bars give category labels plenty of room and sorting makes the ranking immediate.",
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
                "Calling `plt.show()` in headless scripts or tests",
                "return `fig` or `ax` and save with `fig.savefig(...)` instead",
            ),
            (
                "Leaving bar charts in alphabetical order",
                "sort by value so the reader sees the ranking immediately",
            ),
            (
                "Using red and green as the only visual distinction",
                "use colour-blind-safe palettes like seaborn's `'colorblind'` or Okabe-Ito hex codes",
            ),
            (
                "Forgetting `plt.close(fig)` in loops",
                "close figures after saving so matplotlib does not leak memory",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("102.08")
    return


if __name__ == "__main__":
    app.run()
