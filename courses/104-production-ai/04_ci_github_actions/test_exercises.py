"""Grader for lesson 104.04 — CI with GitHub Actions."""

from __future__ import annotations

import pytest
import yaml


def test_make_workflow(ex):
    wf = ex.make_workflow(["3.12", "3.13"])
    # Must round-trip cleanly through YAML
    dumped = yaml.safe_dump(wf)
    loaded = yaml.safe_load(dumped)
    assert set(loaded["on"]) == {"push", "pull_request"}, "Include both triggers"
    assert loaded["name"]
    job = loaded["jobs"]["test"]
    assert job["strategy"]["matrix"]["python"] == ["3.12", "3.13"]
    assert job["runs-on"] == "ubuntu-latest"
    assert any(step.get("uses") == "actions/checkout@v4" for step in job["steps"])
    commands = "\n".join(step.get("run", "") for step in job["steps"])
    assert "ruff" in commands and "pytest" in commands, "Lint and test on every version"


def test_make_workflow__empty_raises(ex):
    with pytest.raises(ValueError):
        ex.make_workflow([])


def test_has_required_steps__true(ex):
    wf = {
        "jobs": {
            "ci": {
                "steps": [
                    {"uses": "actions/checkout@v4"},
                    {"run": "uv run ruff check ."},
                    {"run": "uv run pytest -q"},
                ]
            }
        }
    }
    assert ex.has_required_steps(wf) is True


def test_has_required_steps__missing_pytest(ex):
    wf = {
        "jobs": {
            "ci": {
                "steps": [
                    {"uses": "actions/checkout@v4"},
                    {"run": "uv run ruff check ."},
                ]
            }
        }
    }
    assert ex.has_required_steps(wf) is False


def test_matrix_size(ex):
    wf = {
        "jobs": {
            "framework": {
                "strategy": {"matrix": {"os": ["ubuntu", "windows"], "python": ["3.12", "3.13"]}}
            },
            "docs": {"steps": []},
        }
    }
    assert ex.matrix_size(wf) == 5


def test_matrix_size__empty_jobs(ex):
    assert ex.matrix_size({"jobs": {}}) == 0


def test_matrix_size__only_list_dimensions(ex):
    matrix = {"python": ["3.12", "3.13"], "include": [{"python": "3.11"}], "exclude": []}
    wf = {"jobs": {"test": {"strategy": {"matrix": matrix}}}}
    assert ex.matrix_size(wf) == 2, "Count base combinations; ignore include and exclude"
