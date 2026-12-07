"""Exercises for 103.08 — Databricks Jobs & Asset Bundles."""

from __future__ import annotations

from typing import Any


def build_bundle_dict(
    name: str,
    job_name: str,
    task_key: str,
    script_path: str,
    targets: list[str] | None = None,
) -> dict[str, Any]:
    """Build a Databricks Asset Bundle dictionary ready to dump to ``databricks.yml``.

    Structure:
    - ``bundle``: ``{"name": name}``
    - ``resources``: ``{"jobs": {job_name: {"name": job_name, "tasks": [{"task_key": task_key, "spark_python_task": {"python_file": script_path}}]}}}``
    - ``targets``: one entry per target in ``targets`` (defaults to ``["dev", "prod"]``).
      For ``"dev"`` set ``{"mode": "development", "default": True}``;
      for ``"prod"`` set ``{"mode": "production"}``;
      for any other target name set ``{"mode": "development"}``.

    >>> b = build_bundle_dict("harbor", "daily_sales", "run_gold", "src/gold.py")
    >>> b["bundle"]["name"]
    'harbor'
    >>> list(b["targets"].keys())
    ['dev', 'prod']
    """
    raise NotImplementedError


def validate_bundle_yaml(yaml_text: str) -> list[str]:
    """Validate a ``databricks.yml`` string and return a list of problems (empty if valid).

    Check:
    1. Valid YAML that parses to a mapping (``dict``).
    2. ``bundle.name`` is a non-empty string.
    3. ``targets`` is a non-empty mapping.
    4. If ``resources.jobs`` is present, every job must have a non-empty ``tasks`` list
       and every task must have a non-empty ``task_key``.

    >>> validate_bundle_yaml("bundle:\n  name: harbor\ntargets:\n  dev:\n    mode: development\n")
    []
    """
    raise NotImplementedError


def add_task_dependency(
    job: dict[str, Any], task_key: str, depends_on: list[str]
) -> dict[str, Any]:
    """Return a deep copy of ``job`` with ``depends_on`` set on the matching task.

    Each dependency ``dep`` in ``depends_on`` becomes ``{"task_key": dep}``.
    Raise ``KeyError`` if ``task_key`` is not found in ``job['tasks']``.

    >>> job = {"name": "etl", "tasks": [{"task_key": "bronze"}, {"task_key": "silver"}]}
    >>> updated = add_task_dependency(job, "silver", ["bronze"])
    >>> updated["tasks"][1]["depends_on"]
    [{'task_key': 'bronze'}]
    """
    raise NotImplementedError


def resolve_target_params(bundle: dict[str, Any], target: str) -> dict[str, Any]:
    """Resolve bundle variables for a specific target environment.

    Start from ``bundle.get('variables', {})`` using each variable's ``'default'`` value
    (if present), then overlay ``bundle['targets'][target].get('variables', {})``.
    Raise ``KeyError`` if ``target`` does not exist in ``bundle['targets']``.

    >>> b = {"variables": {"env": {"default": "dev"}}, "targets": {"prod": {"variables": {"env": "prod"}}}}
    >>> resolve_target_params(b, "prod")
    {'env': 'prod'}
    """
    raise NotImplementedError
