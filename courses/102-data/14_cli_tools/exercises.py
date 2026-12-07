"""102.14 · Command-line tools — exercises.

Work in workspace/102.14/exercises.py, then run `uv run course check 102.14`.
"""

from __future__ import annotations

import argparse

import typer

app = typer.Typer(help="Harbor Goods reporting CLI.")


@app.callback()
def _main() -> None:
    """Harbor Goods reporting CLI."""


@app.command()
def summary(
    channel: str | None = typer.Option(None, "--channel", help="Filter by sales channel."),
) -> None:
    """Print total ``net_sales`` for completed Harbor Goods orders.

    When ``--channel`` is given (e.g. ``--channel web``), include only orders
    matching that channel. Print the total formatted to 2 decimal places
    (e.g. ``12345.67`` or ``12,345.67``).

    >>> from typer.testing import CliRunner
    >>> result = CliRunner().invoke(app, ["summary", "--channel", "web"])
    >>> result.exit_code
    0
    """
    raise NotImplementedError


def parse_args(argv: list[str]) -> argparse.Namespace:
    """Parse CLI arguments with ``argparse`` and return the ``Namespace``.

    Supported options:
    - ``--channel`` (str, optional, default ``None``)
    - ``--limit`` (int, optional, default ``10``)
    - ``--verbose`` (boolean flag, default ``False``)

    >>> ns = parse_args(["--channel", "web", "--limit", "5", "--verbose"])
    >>> (ns.channel, ns.limit, ns.verbose)
    ('web', 5, True)
    """
    raise NotImplementedError


def exit_code_for(errors: int) -> int:
    """Return ``0`` when ``errors == 0``, or ``1`` when ``errors > 0``.

    Raises ``ValueError`` if ``errors < 0``.

    >>> exit_code_for(0)
    0
    >>> exit_code_for(3)
    1
    """
    raise NotImplementedError
