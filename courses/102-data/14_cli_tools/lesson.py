import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import argparse
    import io

    import marimo as mo
    import typer
    from rich.console import Console
    from rich.table import Table
    from typer.testing import CliRunner

    from pyclass import data
    from pyclass import lesson as L

    return CliRunner, Console, L, Table, argparse, data, io, mo, typer


@app.cell
def _(L):
    L.header("102.14")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Why build a CLI?

    A **command-line interface (CLI)** turns a script into a repeatable tool that teammates, cron jobs, and CI
    pipelines can run without editing Python code:

    ```bash
    harbor-report summary --channel web
    ```

    Every CLI receives arguments as a list of strings (`sys.argv`), writes results to stdout, writes errors
    to stderr, and finishes with an **exit code**: `0` for success, non-zero (usually `1` or `2`) for failure.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 1 · `sys.argv` and `argparse` (stdlib)

    When you run `python report.py --channel web --limit 5`, Python populates `sys.argv` with
    `["report.py", "--channel", "web", "--limit", "5"]`. Never parse that list by hand — use `argparse`
    (built into Python) for zero-dependency scripts.

    Passing an explicit `argv` list to `parser.parse_args(argv)` makes your parser easy to unit-test.
    """)
    return


@app.cell
def _(argparse):
    _parser = argparse.ArgumentParser(prog="harbor-report", description="Harbor Goods sales report")
    _parser.add_argument("--channel", choices=["web", "store", "wholesale"], default=None)
    _parser.add_argument("--limit", type=int, default=10)
    _parser.add_argument("--verbose", action="store_true")

    _ns = _parser.parse_args(["--channel", "web", "--limit", "5", "--verbose"])
    print(_ns)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 2 · `argparse` vs `Typer`

    | Feature | `argparse` (stdlib) | `Typer` (third-party) |
    |---|---|---|
    | Dependencies | None | `typer` (built on Click) |
    | Type conversion | `type=int` per argument | Python type hints (`limit: int = 10`) |
    | Subcommands | Verbose subparsers | `@app.command()` decorators |
    | `--help` & errors | Plain text | Colorized, structured help |
    | Testing | `parse_args([...])` | `typer.testing.CliRunner` |

    Use `argparse` for tiny zero-dependency scripts; use **Typer** for multi-command tools.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 3 · Building `harbor-report` with Typer

    Define a `typer.Typer()` object and decorate functions with `@app.command()`. Adding a small
    `@app.callback()` keeps `summary` as a named subcommand even when it is the only command.
    """)
    return


@app.cell
def _(data, typer):
    harbor_cli = typer.Typer(help="Harbor Goods reporting CLI.")

    @harbor_cli.callback()
    def _root() -> None:
        """Harbor Goods reporting CLI."""

    @harbor_cli.command()
    def summary(
        channel: str | None = typer.Option(None, "--channel", help="Filter by sales channel."),
    ) -> None:
        """Print completed net sales, optionally filtered by channel."""
        orders = data.load("orders")
        completed = orders[orders["status"] == "completed"]
        if channel is not None:
            if channel not in set(orders["channel"].dropna()):
                typer.echo(f"Unknown channel: {channel}", err=True)
                raise typer.Exit(code=2)
            completed = completed[completed["channel"] == channel]
        total = float(completed["net_sales"].sum())
        typer.echo(
            f"Channel={channel or 'all'} | Orders={len(completed)} | Net sales=${total:,.2f}"
        )

    return (harbor_cli,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 4 · Testing with `CliRunner`

    `typer.testing.CliRunner` runs your CLI in-process, captures stdout/stderr, and returns `result.exit_code`
    and `result.output` — no subprocess needed. Pick a channel below to invoke `harbor_cli` live.
    """)
    return


@app.cell
def _(mo):
    channel_picker = mo.ui.dropdown(
        options=["all", "web", "store", "invalid"],
        value="web",
        label="Simulate `harbor-report summary --channel ...`",
    )
    channel_picker
    return (channel_picker,)


@app.cell
def _(CliRunner, channel_picker, harbor_cli):
    _runner = CliRunner()
    _argv = (
        ["summary"]
        if channel_picker.value == "all"
        else ["summary", "--channel", channel_picker.value]
    )
    _res = _runner.invoke(harbor_cli, _argv)
    print(f"Command:   harbor-report {' '.join(_argv)}")
    print(f"Exit code: {_res.exit_code}")
    print(f"Output:    {_res.output.strip()}")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 5 · Rich tables for human-friendly output

    When your CLI prints summaries for humans, `rich.table.Table` renders aligned columns cleanly.
    (Keep a `--json` flag or plain `typer.echo` when scripts will pipe your output.)
    """)
    return


@app.cell
def _(Console, Table, data, io):
    _orders = data.load("orders")
    _done = _orders[_orders["status"] == "completed"]
    _by_ch = (
        _done.groupby("channel", as_index=False)["net_sales"]
        .sum()
        .sort_values("net_sales", ascending=False)
    )

    _table = Table(title="Harbor Goods — Completed Net Sales")
    _table.add_column("Channel", style="cyan")
    _table.add_column("Net Sales", justify="right", style="green")
    for _row in _by_ch.itertuples():
        _table.add_row(str(_row.channel), f"${float(_row.net_sales):,.2f}")

    _buf = io.StringIO()
    Console(file=_buf, force_terminal=False, width=60).print(_table)
    print(_buf.getvalue())
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 6 · Entry points in `pyproject.toml` & case study: `course`

    To install a command name like `harbor-report` on the user's `PATH`, add a `[project.scripts]` entry in
    `pyproject.toml`:

    ```toml
    [project.scripts]
    harbor-report = "harbor.cli:app"
    ```

    That is exactly how this course's own `course` CLI works! In this repo's `pyproject.toml`,
    `course = "pyclass.cli:app"` wires `uv run course list`, `uv run course check 102.14`, and
    `uv run course verify` to a Typer app with Rich tables and non-zero exit codes when checks fail.
    """)
    return


@app.cell
def _(L):
    q_exit = L.quiz(
        "A CLI command finishes with 3 validation errors. What exit code should it return?",
        [
            "0 (because the Python interpreter did not crash)",
            "A non-zero integer such as 1 or 2",
            "-1",
        ],
        answer="A non-zero integer such as 1 or 2",
        why="Shell scripts and CI pipelines check exit code == 0 for success and non-zero (1..255) for failure.",
    )
    q_exit.ui
    return (q_exit,)


@app.cell
def _(q_exit):
    q_exit.feedback()
    return


@app.cell
def _(L):
    L.mistakes(
        [
            (
                "Returning exit code 0 when a command fails",
                "Raise `typer.Exit(code=1)` (or `sys.exit(1)`) so CI and shell `&&` chains stop on failure.",
            ),
            (
                "Reading `sys.argv` directly inside business logic",
                "Keep CLI parsing thin and pass plain arguments into pure functions that are easy to test.",
            ),
            (
                "Writing error messages to stdout instead of stderr",
                "Use `typer.echo('...', err=True)` so errors don't corrupt piped stdout data.",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("102.14")
    return


if __name__ == "__main__":
    app.run()
