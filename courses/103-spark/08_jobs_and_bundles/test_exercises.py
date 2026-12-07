"""Grader for 103.08 — Databricks Jobs & Asset Bundles."""

from __future__ import annotations

import pytest
import yaml


def test_build_bundle_dict(ex):
    bundle = ex.build_bundle_dict("harbor_etl", "daily_sales", "gold_task", "src/gold.py")
    assert bundle["bundle"]["name"] == "harbor_etl"
    job = bundle["resources"]["jobs"]["daily_sales"]
    assert job["tasks"][0]["task_key"] == "gold_task"
    assert job["tasks"][0]["spark_python_task"]["python_file"] == "src/gold.py"
    assert bundle["targets"]["dev"] == {"mode": "development", "default": True}
    assert bundle["targets"]["prod"] == {"mode": "production"}


def test_build_bundle_dict__custom_targets(ex):
    bundle = ex.build_bundle_dict("harbor", "j", "t", "run.py", targets=["staging", "prod"])
    assert set(bundle["targets"].keys()) == {"staging", "prod"}
    assert bundle["targets"]["staging"]["mode"] == "development"


def test_validate_bundle_yaml__valid(ex):
    bundle = ex.build_bundle_dict("harbor", "daily_sales", "run", "src/run.py")
    problems = ex.validate_bundle_yaml(yaml.safe_dump(bundle))
    assert problems == []


def test_validate_bundle_yaml__catches_errors(ex):
    bad_yaml = "bundle:\n  name: ''\nresources:\n  jobs:\n    etl:\n      tasks: []\n"
    problems = ex.validate_bundle_yaml(bad_yaml)
    assert len(problems) >= 3, f"Expected at least 3 problems, got {problems}"
    assert ex.validate_bundle_yaml("not: [valid: yaml") != []


def test_add_task_dependency(ex):
    job = {"name": "medallion", "tasks": [{"task_key": "bronze"}, {"task_key": "silver"}]}
    updated = ex.add_task_dependency(job, "silver", ["bronze"])
    assert updated["tasks"][1]["depends_on"] == [{"task_key": "bronze"}]
    assert "depends_on" not in job["tasks"][1], "Do not mutate the input job dict"


def test_add_task_dependency__missing_task(ex):
    job = {"name": "medallion", "tasks": [{"task_key": "bronze"}]}
    with pytest.raises(KeyError):
        ex.add_task_dependency(job, "gold", ["bronze"])


def test_resolve_target_params(ex):
    bundle = {
        "variables": {
            "catalog": {"default": "harbor_dev"},
            "schema": {"default": "analytics"},
        },
        "targets": {
            "dev": {"mode": "development"},
            "prod": {"mode": "production", "variables": {"catalog": "harbor_prod"}},
        },
    }
    assert ex.resolve_target_params(bundle, "dev") == {
        "catalog": "harbor_dev",
        "schema": "analytics",
    }
    assert ex.resolve_target_params(bundle, "prod") == {
        "catalog": "harbor_prod",
        "schema": "analytics",
    }
    with pytest.raises(KeyError):
        ex.resolve_target_params(bundle, "unknown")
