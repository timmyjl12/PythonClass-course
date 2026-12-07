"""Grader for 102.14 · Command-line tools."""

import math
import re

import pytest
from typer.testing import CliRunner

from pyclass import data

runner = CliRunner()


def _extract_number(text: str) -> float:
    matches = re.findall(r"[0-9][0-9,]*\.[0-9]+", text)
    assert matches, f"expected a decimal total in output, got: {text!r}"
    return float(matches[-1].replace(",", ""))


def test_app__summary_web(ex):
    orders = data.load("orders")
    expected = float(
        orders.loc[
            (orders["status"] == "completed") & (orders["channel"] == "web"),
            "net_sales",
        ].sum()
    )
    result = runner.invoke(ex.app, ["summary", "--channel", "web"])
    assert result.exit_code == 0, f"command failed: {result.exception or result.output}"
    got = _extract_number(result.output)
    assert math.isclose(got, expected, abs_tol=0.05), (
        f"expected web net_sales {expected:,.2f}, got {got:,.2f}"
    )


def test_app__summary_all(ex):
    orders = data.load("orders")
    expected = float(orders.loc[orders["status"] == "completed", "net_sales"].sum())
    result = runner.invoke(ex.app, ["summary"])
    assert result.exit_code == 0, f"command failed: {result.exception or result.output}"
    got = _extract_number(result.output)
    assert math.isclose(got, expected, abs_tol=0.05), (
        f"expected total net_sales {expected:,.2f}, got {got:,.2f}"
    )


def test_parse_args(ex):
    ns = ex.parse_args(["--channel", "store", "--limit", "25", "--verbose"])
    assert ns.channel == "store"
    assert ns.limit == 25
    assert ns.verbose is True


def test_parse_args__defaults(ex):
    ns = ex.parse_args([])
    assert ns.channel is None
    assert ns.limit == 10
    assert ns.verbose is False


def test_exit_code_for(ex):
    assert ex.exit_code_for(0) == 0
    assert ex.exit_code_for(1) == 1
    assert ex.exit_code_for(42) == 1


def test_exit_code_for__negative_raises(ex):
    with pytest.raises(ValueError):
        ex.exit_code_for(-1)
