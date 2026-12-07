"""Reference solutions for 103.08 — Databricks Jobs & Asset Bundles."""

from __future__ import annotations

import copy
from typing import Any

import yaml


def build_bundle_dict(
    name: str,
    job_name: str,
    task_key: str,
    script_path: str,
    targets: list[str] | None = None,
) -> dict[str, Any]:
    target_names = targets if targets is not None else ["dev", "prod"]
    target_map: dict[str, dict[str, Any]] = {}
    for t in target_names:
        if t == "dev":
            target_map[t] = {"mode": "development", "default": True}
        elif t == "prod":
            target_map[t] = {"mode": "production"}
        else:
            target_map[t] = {"mode": "development"}
    return {
        "bundle": {"name": name},
        "resources": {
            "jobs": {
                job_name: {
                    "name": job_name,
                    "tasks": [
                        {
                            "task_key": task_key,
                            "spark_python_task": {"python_file": script_path},
                        }
                    ],
                }
            }
        },
        "targets": target_map,
    }


def validate_bundle_yaml(yaml_text: str) -> list[str]:
    try:
        doc = yaml.safe_load(yaml_text)
    except yaml.YAMLError as exc:
        return [f"Invalid YAML: {exc}"]
    if not isinstance(doc, dict):
        return ["Bundle root must be a YAML mapping."]

    problems: list[str] = []
    bundle = doc.get("bundle")
    if (
        not isinstance(bundle, dict)
        or not isinstance(bundle.get("name"), str)
        or not bundle["name"].strip()
    ):
        problems.append("bundle.name must be a non-empty string.")

    targets = doc.get("targets")
    if not isinstance(targets, dict) or not targets:
        problems.append("targets must be a non-empty mapping.")

    resources = doc.get("resources")
    if isinstance(resources, dict) and "jobs" in resources:
        jobs = resources["jobs"]
        if not isinstance(jobs, dict):
            problems.append("resources.jobs must be a mapping.")
        else:
            for job_id, job_cfg in jobs.items():
                tasks = job_cfg.get("tasks") if isinstance(job_cfg, dict) else None
                if not isinstance(tasks, list) or not tasks:
                    problems.append(f"Job '{job_id}' must define a non-empty tasks list.")
                    continue
                for idx, task in enumerate(tasks):
                    if (
                        not isinstance(task, dict)
                        or not isinstance(task.get("task_key"), str)
                        or not task["task_key"].strip()
                    ):
                        problems.append(
                            f"Job '{job_id}' task #{idx} is missing a non-empty task_key."
                        )
    return problems


def add_task_dependency(
    job: dict[str, Any], task_key: str, depends_on: list[str]
) -> dict[str, Any]:
    updated = copy.deepcopy(job)
    for task in updated.get("tasks", []):
        if task.get("task_key") == task_key:
            task["depends_on"] = [{"task_key": dep} for dep in depends_on]
            return updated
    raise KeyError(f"Task {task_key!r} not found in job")


def resolve_target_params(bundle: dict[str, Any], target: str) -> dict[str, Any]:
    targets = bundle.get("targets", {})
    if target not in targets:
        raise KeyError(f"Unknown target {target!r}")
    resolved: dict[str, Any] = {}
    for var_name, spec in bundle.get("variables", {}).items():
        if isinstance(spec, dict) and "default" in spec:
            resolved[var_name] = spec["default"]
    target_vars = targets[target].get("variables", {}) if isinstance(targets[target], dict) else {}
    resolved.update(target_vars)
    return resolved
