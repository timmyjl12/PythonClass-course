"""102.09 · Statistics & regression — reference solutions."""

from collections.abc import Sequence

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split


def summary_stats(s: pd.Series) -> dict[str, float | int]:
    clean = s.dropna()
    return {
        "count": int(clean.count()),
        "mean": round(float(clean.mean()), 2),
        "median": round(float(clean.median()), 2),
        "std": round(float(clean.std()), 2),
        "min": round(float(clean.min()), 2),
        "max": round(float(clean.max()), 2),
    }


def correlation(df: pd.DataFrame, a: str, b: str) -> float:
    return round(float(df[a].corr(df[b])), 4)


def permutation_test(
    a: Sequence[float] | pd.Series,
    b: Sequence[float] | pd.Series,
    n: int = 1000,
    seed: int = 0,
) -> float:
    arr_a = np.asarray(a, dtype=float)
    arr_b = np.asarray(b, dtype=float)
    observed = abs(arr_a.mean() - arr_b.mean())
    pooled = np.concatenate([arr_a, arr_b])
    n_a = len(arr_a)
    rng = np.random.default_rng(seed)
    extreme = 0
    for _ in range(n):
        perm = rng.permutation(pooled)
        if abs(perm[:n_a].mean() - perm[n_a:].mean()) >= observed:
            extreme += 1
    return float(extreme / n)


def fit_order_model(df: pd.DataFrame) -> tuple[LinearRegression, float]:
    data_df = df[df["status"] == "completed"] if "status" in df.columns else df
    X = pd.get_dummies(data_df[["item_count", "channel"]], columns=["channel"], dtype=float)
    y = data_df["order_total"].astype(float)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    model = LinearRegression()
    model.fit(X_train, y_train)
    preds = model.predict(X_test)
    mae = float(mean_absolute_error(y_test, preds))
    return model, mae
