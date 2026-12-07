"""102.09 · Statistics & regression — exercises.

Work in workspace/102.09/exercises.py, then run `uv run course check 102.09`.
"""

from collections.abc import Sequence

import pandas as pd
from sklearn.linear_model import LinearRegression


def summary_stats(s: pd.Series) -> dict[str, float | int]:
    """Return descriptive statistics for a numeric Series (ignoring NaN values).

    Returns a dict with keys: ``count`` (int), ``mean``, ``median``, ``std``,
    ``min``, ``max`` (all Python floats rounded to 2 decimal places).

    >>> summary_stats(pd.Series([10.0, 20.0, 30.0]))['median']
    20.0
    """
    raise NotImplementedError


def correlation(df: pd.DataFrame, a: str, b: str) -> float:
    """Return the Pearson correlation between columns ``a`` and ``b``, rounded to 4 dp.

    >>> df = pd.DataFrame({'x': [1, 2, 3, 4], 'y': [2, 4, 6, 8]})
    >>> correlation(df, 'x', 'y')
    1.0
    """
    raise NotImplementedError


def permutation_test(
    a: Sequence[float] | pd.Series,
    b: Sequence[float] | pd.Series,
    n: int = 1000,
    seed: int = 0,
) -> float:
    """Two-sided permutation test p-value for the difference in means between ``a`` and ``b``.

    Use ``np.random.default_rng(seed)`` to permute the pooled values ``n`` times.
    Return the fraction of permutations whose absolute difference in means is
    greater than or equal to the observed absolute difference.

    >>> permutation_test([10, 11, 12, 13], [100, 101, 102, 103], n=500, seed=0) < 0.05
    True
    """
    raise NotImplementedError


def fit_order_model(df: pd.DataFrame) -> tuple[LinearRegression, float]:
    """Fit a LinearRegression predicting ``order_total`` from ``item_count`` and ``channel``.

    Filter to ``status == 'completed'`` if a ``status`` column is present.
    One-hot encode ``channel`` with ``pd.get_dummies(..., columns=['channel'])``,
    split 80/20 with ``train_test_split(..., test_size=0.2, random_state=42)``,
    fit ``LinearRegression()``, and return ``(model, test_mae)`` where ``test_mae``
    is a Python float.

    >>> # model, mae = fit_order_model(orders)
    >>> # isinstance(model, LinearRegression) and mae >= 0
    """
    raise NotImplementedError
