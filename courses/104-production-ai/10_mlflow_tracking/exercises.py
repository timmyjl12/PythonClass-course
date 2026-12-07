"""Exercises for 104.10 — Experiment tracking with MLflow."""

from __future__ import annotations

from typing import Any


def log_run(
    params: dict[str, Any],
    metrics: dict[str, float],
    tracking_uri: str,
    experiment: str = "harbor-forecast",
) -> str:
    """Log one MLflow run with the given params and metrics, and return its run_id.

    Use an ``MlflowClient`` or ``mlflow.set_tracking_uri(tracking_uri)`` and
    ``mlflow.set_experiment(experiment)``, start a run, log all ``params`` and
    ``metrics``, and return ``run.info.run_id``.

    >>> # run_id = log_run({'window': 3}, {'mae': 12.5}, tracking_uri)
    """
    raise NotImplementedError


def best_run(
    tracking_uri: str,
    experiment: str,
    metric: str,
    lower_is_better: bool = True,
) -> dict[str, Any]:
    """Find the best run in an MLflow experiment by a single metric.

    Return a dict with keys ``"run_id"`` (str), ``"metric"`` (float), and
    ``"params"`` (dict[str, str]).
    Raise ``ValueError`` if the experiment does not exist or has no runs with
    the requested metric.

    >>> # best_run(tracking_uri, 'harbor-forecast', 'mae', lower_is_better=True)
    """
    raise NotImplementedError


def eval_answers(preds: list[str], refs: list[str]) -> dict[str, float]:
    """Score predicted answers against reference answers (case-insensitive).

    For each pair ``(pred, ref)`` (after ``.strip().lower()``):
    - ``exact_match``: fraction where ``pred == ref``
    - ``contains``: fraction where ``ref in pred``

    Round both values to 4 decimal places. Raise ``ValueError`` if ``preds``
    and ``refs`` have different lengths or are empty.

    >>> eval_answers(['The answer is 42', 'Northeast'], ['42', 'Northeast'])
    {'exact_match': 0.5, 'contains': 1.0}
    """
    raise NotImplementedError
