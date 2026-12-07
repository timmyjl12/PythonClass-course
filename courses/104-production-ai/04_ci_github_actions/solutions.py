"""Reference solutions for lesson 104.04 — CI with GitHub Actions."""

from __future__ import annotations


def make_workflow(python_versions: list[str]) -> dict:
    """Build a GitHub Actions workflow dict for testing across `python_versions`."""
    if not python_versions:
        raise ValueError("python_versions must not be empty")
    return {
        "name": "ci",
        "on": {"push": None, "pull_request": None},
        "jobs": {
            "test": {
                "runs-on": "ubuntu-latest",
                "strategy": {
                    "fail-fast": False,
                    "matrix": {"python": list(python_versions)},
                },
                "steps": [
                    {"uses": "actions/checkout@v4"},
                    {
                        "uses": "astral-sh/setup-uv@v6",
                        "with": {"python-version": "${{ matrix.python }}", "enable-cache": True},
                    },
                    {"run": "uv sync --locked"},
                    {"name": "Lint", "run": "uv run ruff check ."},
                    {"name": "Test", "run": "uv run pytest"},
                ],
            }
        },
    }


def has_required_steps(wf: dict) -> bool:
    """Return True if the workflow `wf` contains checkout, ruff, and pytest steps."""
    has_checkout = False
    has_ruff = False
    has_pytest = False
    for job in wf.get("jobs", {}).values():
        for step in job.get("steps", []):
            uses = str(step.get("uses", ""))
            run = str(step.get("run", ""))
            if uses.startswith("actions/checkout"):
                has_checkout = True
            if "ruff" in run:
                has_ruff = True
            if "pytest" in run:
                has_pytest = True
    return has_checkout and has_ruff and has_pytest


def matrix_size(wf: dict) -> int:
    """Return the total number of job runs expanded from all job matrices in `wf`."""
    total = 0
    for job in wf.get("jobs", {}).values():
        matrix = job.get("strategy", {}).get("matrix")
        if not isinstance(matrix, dict):
            total += 1
            continue
        count = 1
        for key, val in matrix.items():
            if key in {"include", "exclude"}:
                continue
            if isinstance(val, list):
                count *= len(val)
        total += count
    return total
