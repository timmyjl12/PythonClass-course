"""Grader for 102.08 (Visualization)."""

import matplotlib

matplotlib.use("Agg")

import matplotlib.axes
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import plotly.graph_objects as go
import pytest

from pyclass import data


@pytest.fixture(scope="module")
def monthly():
    orders = data.load("orders")
    done = orders[orders["status"] == "completed"]
    return done.set_index("order_date")["net_sales"].resample("MS").sum()


@pytest.fixture(scope="module")
def by_category():
    items = data.load("order_items")
    products = data.load("products")
    joined = items.merge(products[["product_id", "category"]], on="product_id")
    return (
        joined.groupby("category", as_index=False)["net_amount"]
        .sum()
        .rename(columns={"net_amount": "net_sales"})
    )


def test_monthly_line(ex, monthly):
    ax = ex.monthly_line(monthly)
    try:
        assert isinstance(ax, matplotlib.axes.Axes), "return a matplotlib Axes"
        assert len(ax.lines) >= 1, "plot at least one line"
        assert ax.get_title().strip() != "", "set a non-empty title"
        assert ax.get_ylabel().strip() != "", "set a non-empty y-axis label"
        assert len(ax.lines[0].get_ydata()) == len(monthly)
    finally:
        plt.close("all")


def test_category_bar_plotly(ex, by_category):
    fig = ex.category_bar_plotly(by_category)
    assert isinstance(fig, go.Figure), "return a Plotly Figure"
    assert len(fig.data) >= 1, "figure must contain at least one trace"
    assert fig.data[0].orientation == "h", "set orientation='h' for horizontal bars"
    assert fig.layout.title.text, "set a non-empty title"
    x_vals = list(fig.data[0].x)
    assert x_vals[-1] == max(x_vals), "sort ascending so the largest bar sits at the top"


def test_save_png(ex, tmp_path):
    fig, ax = plt.subplots()
    ax.plot([1, 2, 3], [2, 4, 3])
    target = tmp_path / "nested" / "sales.png"
    try:
        got = ex.save_png(fig, target)
        assert got == target
        assert target.exists(), "PNG file was not created"
        assert target.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n", "output is not a valid PNG"
    finally:
        plt.close(fig)


def test_currency_formatter(ex):
    fmt = ex.currency_formatter()
    assert isinstance(fmt, mtick.FuncFormatter), "return a matplotlib.ticker.FuncFormatter"
    assert fmt(12500, None) == "$12,500"
    assert fmt(0, None) == "$0"
    assert fmt(1234567, None) == "$1,234,567"
