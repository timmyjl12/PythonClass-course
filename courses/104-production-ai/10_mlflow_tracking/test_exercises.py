"""Grader for lesson 104.10 — MLflow tracking & GenAI evaluation."""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from mlflow import MlflowClient

os.environ.setdefault("MLFLOW_ALLOW_FILE_STORE", "true")


def test_log_run(ex, tmp_path: Path) -> None:
    uri = (tmp_path / "mlruns").as_uri()
    run_id = ex.log_run({"model": "ridge", "alpha": 1.0}, {"mae": 12.5, "r2": 0.85}, uri)
    assert isinstance(run_id, str) and run_id
    run = MlflowClient(tracking_uri=uri).get_run(run_id)
    assert run.data.params == {"model": "ridge", "alpha": "1.0"}
    assert run.data.metrics == {"mae": 12.5, "r2": 0.85}


def test_log_run__persists_all_fields_in_requested_experiment(ex, tmp_path: Path) -> None:
    uri = (tmp_path / "tracking").as_uri()
    run_id = ex.log_run(
        {"model": "linear_trend", "features": 4},
        {"mae": 8.25, "rmse": 10.5, "r2": -0.2},
        uri,
        experiment="sales-forecast",
    )
    client = MlflowClient(tracking_uri=uri)
    run = client.get_run(run_id)
    assert run.info.experiment_id == client.get_experiment_by_name("sales-forecast").experiment_id
    assert run.data.params == {"model": "linear_trend", "features": "4"}
    assert run.data.metrics == {"mae": 8.25, "rmse": 10.5, "r2": -0.2}


def test_best_run(ex, tmp_path: Path) -> None:
    uri = (tmp_path / "mlruns").as_uri()
    id_a = ex.log_run({"window": 3}, {"mae": 25.0}, uri, experiment="forecast")
    id_b = ex.log_run({"window": 6}, {"mae": 14.2}, uri, experiment="forecast")
    best = ex.best_run(uri, "forecast", "mae")
    assert best["run_id"] == id_b
    assert best["metric"] == pytest.approx(14.2)
    assert best["params"]["window"] == "6"
    assert best["run_id"] != id_a


def test_best_run__unknown_experiment(ex, tmp_path: Path) -> None:
    uri = (tmp_path / "mlruns").as_uri()
    with pytest.raises(ValueError):
        ex.best_run(uri, "does_not_exist", "mae")


def test_eval_answers(ex) -> None:
    res = ex.eval_answers(
        ["Northeast", "The answer is 42.", "wrong"],
        ["northeast", "42", "100"],
    )
    assert res["exact_match"] == pytest.approx(1 / 3, abs=1e-3)
    assert res["contains"] == pytest.approx(2 / 3, abs=1e-3)


def test_eval_answers__empty_raises(ex) -> None:
    with pytest.raises(ValueError):
        ex.eval_answers([], [])


def test_eval_answers__length_mismatch_raises(ex) -> None:
    with pytest.raises(ValueError):
        ex.eval_answers(["a"], ["a", "b"])
