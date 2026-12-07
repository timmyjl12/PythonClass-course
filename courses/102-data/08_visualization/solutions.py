"""102.08 · Visualization — reference solutions."""

from pathlib import Path

import matplotlib.axes
import matplotlib.figure
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def currency_formatter() -> mtick.FuncFormatter:
    return mtick.FuncFormatter(lambda x, _pos: f"${x:,.0f}")


def monthly_line(monthly: pd.Series) -> matplotlib.axes.Axes:
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(monthly.index, monthly.values, marker="o", linewidth=2, color="#0072B2")
    ax.set_title("Monthly Net Sales")
    ax.set_ylabel("Net Sales ($)")
    ax.yaxis.set_major_formatter(currency_formatter())
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    return ax


def category_bar_plotly(df: pd.DataFrame) -> go.Figure:
    ordered = df.sort_values("net_sales", ascending=True)
    fig = px.bar(
        ordered,
        x="net_sales",
        y="category",
        orientation="h",
        title="Net Sales by Category",
        color_discrete_sequence=["#0072B2"],
    )
    fig.update_layout(xaxis_tickprefix="$", xaxis_tickformat=",.0f")
    return fig


def save_png(fig: matplotlib.figure.Figure, path: str | Path) -> Path:
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=150, bbox_inches="tight")
    return out
