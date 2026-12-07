"""Exercises for lesson 104.04 — CI with GitHub Actions."""

from __future__ import annotations


def make_workflow(python_versions: list[str]) -> dict:
    """Build a GitHub Actions workflow dict for testing across `python_versions`.

    Requirements:
    - Raises `ValueError` if `python_versions` is empty.
    - Top-level keys: `'name'`, `'on'` (with `'push'` and `'pull_request'`), and `'jobs'`.
    - `'jobs'` has a `'test'` job with `runs-on: 'ubuntu-latest'`,
      `strategy.matrix.python == list(python_versions)`, and `steps` that include
      `actions/checkout@v4`, a `ruff` step, and a `pytest` step.

    >>> wf = make_workflow(["3.12", "3.13"])
    >>> wf["jobs"]["test"]["strategy"]["matrix"]["python"]
    ['3.12', '3.13']
    """
    raise NotImplementedError


def has_required_steps(wf: dict) -> bool:
    """Return True if the workflow `wf` contains checkout, ruff, and pytest steps.

    Inspect all steps across all jobs in `wf.get('jobs', {})`. This is a text
    check for practice, not proof that the commands actually run.
    - checkout: any step whose `'uses'` starts with `'actions/checkout'`
    - ruff: any step whose `'run'` contains `'ruff'`
    - pytest: any step whose `'run'` contains `'pytest'`

    >>> has_required_steps({"jobs": {"test": {"steps": [{"uses": "actions/checkout@v4"}, {"run": "ruff check ."}, {"run": "pytest"}]}}})
    True
    """
    raise NotImplementedError


def matrix_size(wf: dict) -> int:
    """Return the total number of base job runs implied by the matrices in `wf`.

    For each job in `wf.get('jobs', {}).values()`:
    - If the job has no `strategy.matrix`, it counts as 1 run.
    - Otherwise multiply the lengths of all list values in `strategy.matrix`
      (ignoring `'include'` and `'exclude'`).

    >>> wf = {"jobs": {"a": {"strategy": {"matrix": {"os": ["ubuntu", "windows"], "py": ["3.12", "3.13"]}}}, "b": {"steps": []}}}
    >>> matrix_size(wf)
    5
    """
    raise NotImplementedError
