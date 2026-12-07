"""102.14 · Command-line tools — reference solutions."""

from __future__ import annotations

import argparse

import typer

from pyclass import data

app = typer.Typer(help="Harbor Goods reporting CLI.")


@app.callback()
def _main() -> None:
    """Harbor Goods reporting CLI."""


@app.command()
def summary(
    channel: str | None = typer.Option(None, "--channel", help="Filter by sales channel."),
) -> None:
    """Print total net_sales for completed orders, optionally filtered by channel."""
    orders = data.load("orders")
    completed = orders[orders["status"] == "completed"]
    if channel is not None:
        completed = completed[completed["channel"] == channel]
    total = float(completed["net_sales"].sum())
    typer.echo(f"{total:,.2f}")


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="harbor-report")
    parser.add_argument("--channel", default=None)
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--verbose", action="store_true")
    return parser.parse_args(argv)


def exit_code_for(errors: int) -> int:
    if errors < 0:
        raise ValueError("errors must be non-negative")
    return 0 if errors == 0 else 1
