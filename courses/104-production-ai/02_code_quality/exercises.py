"""Exercises for lesson 104.02 — Code quality."""

from __future__ import annotations


def fix_style(code: str) -> str:
    r"""Format Python source code using Ruff (`sys.executable -m ruff format -`).

    Returns the formatted source string.

    >>> fix_style("x=1+2\n")
    'x = 1 + 2\n'
    """
    raise NotImplementedError


def count_todo(code: str) -> int:
    r"""Count Python comments in `code` containing the word `TODO` (case-insensitive).

    Count a comment at most once. Ignore string literals and longer words like TODOLIST.

    >>> count_todo("x = 1  # TODO: fix\ny = 'TODO'\n")
    1
    """
    raise NotImplementedError


def cyclomatic_estimate(code: str) -> int:
    r"""Estimate the cyclomatic complexity of a Python code snippet using `ast`.

    Start at 1, then add:
    - 1 for each `If`, `For`, `AsyncFor`, `While`, `ExceptHandler`, `IfExp`
    - `len(node.values) - 1` for each `BoolOp` (`and` / `or`)

    >>> cyclomatic_estimate("def f(x):\n    return x + 1\n")
    1
    >>> cyclomatic_estimate("def f(x):\n    if x > 0 and x < 10:\n        return x\n    return 0\n")
    3
    """
    raise NotImplementedError


def precommit_config() -> dict:
    """Return a valid `.pre-commit-config.yaml` structure as a Python dict.

    Include a top-level `'repos'` list with an entry for
    `https://github.com/astral-sh/ruff-pre-commit`. Give it a pinned `'rev'` and a
    `'hooks'` list of dicts with `'id'` keys for Ruff linting (`'ruff'` or `'ruff-check'`)
    and formatting (`'ruff-format'`).

    >>> cfg = precommit_config()
    >>> "repos" in cfg and len(cfg["repos"]) >= 1
    True
    """
    raise NotImplementedError
