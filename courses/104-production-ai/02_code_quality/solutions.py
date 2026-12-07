"""Reference solutions for lesson 104.02 — Code quality."""

from __future__ import annotations

import ast
import io
import re
import subprocess
import sys
import tokenize

_DECISION_NODES = (
    ast.If,
    ast.For,
    ast.AsyncFor,
    ast.While,
    ast.ExceptHandler,
    ast.IfExp,
)


def fix_style(code: str) -> str:
    """Format Python source code using Ruff (`sys.executable -m ruff format -`)."""
    result = subprocess.run(
        [sys.executable, "-m", "ruff", "format", "--no-cache", "-"],
        input=code,
        encoding="utf-8",
        timeout=15,
        capture_output=True,
        check=True,
    )
    return result.stdout


def count_todo(code: str) -> int:
    """Count how many Python comments in `code` contain `TODO` (case-insensitive)."""
    count = 0
    for tok in tokenize.generate_tokens(io.StringIO(code).readline):
        if tok.type == tokenize.COMMENT and re.search(r"\bTODO\b", tok.string, re.IGNORECASE):
            count += 1
    return count


def cyclomatic_estimate(code: str) -> int:
    """Estimate the cyclomatic complexity of a Python code snippet using `ast`."""
    tree = ast.parse(code)
    complexity = 1
    for node in ast.walk(tree):
        if isinstance(node, _DECISION_NODES):
            complexity += 1
        elif isinstance(node, ast.BoolOp):
            complexity += len(node.values) - 1
    return complexity


def precommit_config() -> dict:
    """Return a valid `.pre-commit-config.yaml` structure as a Python dict."""
    return {
        "repos": [
            {
                "repo": "https://github.com/astral-sh/ruff-pre-commit",
                "rev": "v0.9.0",
                "hooks": [
                    {"id": "ruff", "args": ["--fix"]},
                    {"id": "ruff-format"},
                ],
            }
        ]
    }
