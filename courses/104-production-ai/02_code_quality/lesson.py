import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo

    from pyclass import data
    from pyclass import lesson as L

    return L, data, mo


@app.cell
def _(L):
    L.header("104.02")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Why automate code quality?

    Humans are bad at spotting unused imports, inconsistent spacing, or subtle mutable-default
    bugs during code review. Automated tools catch those in milliseconds so reviewers can
    focus on design and correctness.

    Four pillars of Python code quality:
    1. **Formatting** (`ruff format`) — one consistent style, zero bikeshedding.
    2. **Linting** (`ruff check`) — static analysis for bugs, dead code, and modern idioms.
    3. **Type hints** (`mypy` / `pyright`) — catch mismatched types before runtime.
    4. **Complexity & docs** — keep functions small, readable, and documented.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Running Ruff on a temporary file

    Ruff is installed in this environment. You can run it as `sys.executable -m ruff`.
    Below we write a messy snippet to a temporary directory and run both `ruff check` and
    `ruff format` on it.
    """)
    return


@app.cell
def _():
    import subprocess
    import sys
    import tempfile
    from pathlib import Path

    messy = "import os,sys\ndef add(a,b):\n  x=a+b\n  return x\n"

    with tempfile.TemporaryDirectory() as _tmp:
        _p = Path(_tmp) / "sample.py"
        _p.write_text(messy, encoding="utf-8")
        _ruff = [sys.executable, "-m", "ruff"]
        _check = subprocess.run(
            [*_ruff, "check", "--no-cache", _p.name],
            cwd=_tmp,
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        _fmt = subprocess.run(
            [*_ruff, "format", "--no-cache", _p.name],
            cwd=_tmp,
            capture_output=True,
            text=True,
            timeout=15,
            check=True,
        )
        print("ruff check findings:\n" + _check.stdout)
        print(_fmt.stdout, _p.read_text(encoding="utf-8"))
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Type hints and docstrings

    A **docstring** is a string at the start of a function that explains its contract. Use
    it to record assumptions the types alone cannot describe, such as what amounts exclude.

    Python type hints (`def total(prices: list[float]) -> float:`) are not enforced at
    runtime, but static type checkers (`mypy`, `pyright`) verify them before your code ships.

    Good habits:
    - Annotate function parameters and return types.
    - Use modern built-in generics (`list[str]`, `dict[str, int]`, `str | None`).
    - Keep `Any` rare—every `Any` turns off type checking for that value.
    """)
    return


@app.cell
def _():
    from typing import get_type_hints

    def quote_cents(quantity: int, unit_cents: int) -> int:
        """Return the line total in cents before taxes or discounts."""
        return quantity * unit_cents

    print(quote_cents.__doc__)
    print(get_type_hints(quote_cents))
    print(quote_cents(2, 425))
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Pre-commit hooks

    A **pre-commit hook** runs automatically right before `git commit`. If formatting or
    linting fails, the commit is blocked until you fix it. That keeps `main` clean.

    Pin a revision for consistent rules across developer machines. In this configuration
    lint fixes run first, then formatting. If either hook changes a file, review and stage
    that change before trying the commit again. The notebook displays the config without
    downloading or running hooks.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ```yaml
    repos:
      - repo: https://github.com/astral-sh/ruff-pre-commit
        rev: v0.9.0
        hooks:
          - id: ruff
            args: [--fix]
          - id: ruff-format
    ```
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Measuring complexity with `ast`

    **Cyclomatic complexity** counts the number of independent paths through a function.
    A straight-line function has complexity `1`. Every `if`, `for`, `while`, `except`, or
    extra `and`/`or` adds `1`. Functions above ~10 are usually easier to test if you split
    them up.

    Edit the snippet below to see its estimated complexity.
    """)
    return


@app.cell
def _(mo):
    sample_code = mo.ui.text_area(
        value=(
            "def discount(total: float, vip: bool) -> float:\n"
            "    if total > 100 and vip:\n"
            "        return total * 0.2\n"
            "    elif total > 100:\n"
            "        return total * 0.1\n"
            "    return 0.0\n"
        ),
        label="Python snippet",
        rows=7,
    )
    sample_code
    return (sample_code,)


@app.cell
def _(mo, sample_code):
    import ast

    _nodes = (ast.If, ast.For, ast.AsyncFor, ast.While, ast.ExceptHandler, ast.IfExp)
    try:
        _tree = ast.parse(sample_code.value)
        _c = 1
        for _n in ast.walk(_tree):
            if isinstance(_n, _nodes):
                _c += 1
            elif isinstance(_n, ast.BoolOp):
                _c += len(_n.values) - 1
        _msg = f"Estimated cyclomatic complexity: **{_c}**"
    except SyntaxError as _err:
        _msg = f"SyntaxError: `{_err}`"
    mo.md(_msg)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Read comments without running the code

    Python's `tokenize` module splits source into pieces called **tokens**. The `COMMENT`
    token separates real comments from text that happens to contain a `#`. That matters
    when you count notes such as `TODO`.
    """)
    return


@app.cell
def _():
    import io
    import tokenize

    _source = 'label = "# TODO in a string"  # TODO: review label\n'
    for _token in tokenize.generate_tokens(io.StringIO(_source).readline):
        if _token.type == tokenize.COMMENT:
            print("Comment:", _token.string)
    return


@app.cell
def _(L):
    q1 = L.quiz(
        "What is the difference between `ruff format` and `ruff check`?",
        [
            "`ruff format` rewrites layout/whitespace; `ruff check` finds lint rules like unused imports",
            "`ruff format` runs unit tests; `ruff check` formats code",
            "They do the exact same thing",
        ],
        answer="`ruff format` rewrites layout/whitespace; `ruff check` finds lint rules like unused imports",
        why="Formatter handles style (spacing, quotes, line wrapping); linter checks for bugs, unused names, and idioms.",
    )
    q1.ui
    return (q1,)


@app.cell
def _(q1):
    q1.feedback()
    return


@app.cell
def _(L):
    L.mistakes(
        [
            (
                "Searching for `TODO` with plain `'TODO' in code`",
                "That also matches string literals like `msg = 'TODO'`. Use `tokenize` to inspect only `COMMENT` tokens.",
            ),
            (
                "Running linters only in CI, never locally",
                "Add a pre-commit hook or run `uv run ruff check` before pushing to avoid slow CI round-trips.",
            ),
            (
                "Silencing lint errors with blanket `# noqa` everywhere",
                "Prefer fixing the root cause, or narrow the rule code (e.g. `# noqa: B018`) with a short comment why.",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("104.02")
    return


if __name__ == "__main__":
    app.run()
