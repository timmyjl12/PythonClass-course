"""Reference solutions for lesson 104.10 — MLflow tracking & GenAI evaluation."""

from __future__ import annotations

import os
from typing import Any

import mlflow

os.environ.setdefault("MLFLOW_ALLOW_FILE_STORE", "true")


def log_run(
    params: dict[str, Any],
    metrics: dict[str, float],
    tracking_uri: str,
    experiment: str = "default",
) -> str:
    """Log one MLflow run with params and metrics and return its run_id."""
    mlflow.set_tracking_uri(tracking_uri)
    mlflow.set_experiment(experiment)
    with mlflow.start_run() as run:
        if params:
            mlflow.log_params(params)
        if metrics:
            mlflow.log_metrics({k: float(v) for k, v in metrics.items()})
        return str(run.info.run_id)


def best_run(
    tracking_uri: str,
    experiment: str,
    metric: str,
    lower_is_better: bool = True,
) -> dict[str, Any]:
    """Return metadata for the best run in an MLflow experiment by a single metric."""
    mlflow.set_tracking_uri(tracking_uri)
    exp = mlflow.get_experiment_by_name(experiment)
    if exp is None:
        raise ValueError(f"Experiment not found: {experiment}")
    direction = "ASC" if lower_is_better else "DESC"
    runs = mlflow.search_runs(
        experiment_ids=[exp.experiment_id],
        order_by=[f"metrics.{metric} {direction}"],
    )
    metric_col = f"metrics.{metric}"
    if runs.empty or metric_col not in runs.columns:
        raise ValueError(f"No runs with metric {metric!r} in experiment {experiment!r}")
    valid = runs.dropna(subset=[metric_col])
    if valid.empty:
        raise ValueError(f"No runs with non-null metric {metric!r}")
    top = valid.iloc[0]
    params = {
        col.removeprefix("params."): top[col]
        for col in valid.columns
        if col.startswith("params.") and top[col] is not None
    }
    return {
        "run_id": str(top["run_id"]),
        "metric": float(top[metric_col]),
        "params": params,
    }


def eval_answers(preds: list[str], refs: list[str]) -> dict[str, float]:
    """Score predicted answers against reference answers using exact_match and contains."""
    if len(preds) != len(refs):
        raise ValueError("preds and refs must have the same length")
    n = len(preds)
    if n == 0:
        raise ValueError("preds and refs must not be empty")
    exact = 0
    contained = 0
    for pred, ref in zip(preds, refs, strict=True):
        p = pred.strip().lower()
        r = ref.strip().lower()
        if p == r:
            exact += 1
        if r in p:
            contained += 1
    return {
        "exact_match": round(exact / n, 4),
        "contains": round(contained / n, 4),
        "count": n,
    }
