"""Exercises for 103.04 — Delta Lake."""

from __future__ import annotations

from typing import Any


def write_and_read_delta(spark: Any, df: Any, path: str) -> Any:
    """Write ``df`` as a Delta table (overwrite mode) at ``path``, then read it back.

    >>> write_and_read_delta(spark, df, str(tmp_path / 'tbl')).count() == df.count()
    True
    """
    raise NotImplementedError


def upsert_delta(spark: Any, target_path: str, updates_df: Any, key_col: str) -> Any:
    """Merge ``updates_df`` into the Delta table at ``target_path`` on ``key_col``.

    Matching rows are updated (``whenMatchedUpdateAll``); non-matching rows are
    inserted (``whenNotMatchedInsertAll``). Return the updated Delta DataFrame.

    >>> upsert_delta(spark, path, updates, 'order_id').count() >= updates.count()
    True
    """
    raise NotImplementedError


def read_version(spark: Any, path: str, version: int) -> Any:
    """Read the Delta table at ``path`` as of integer ``version``.

    >>> read_version(spark, path, 0).count() > 0
    True
    """
    raise NotImplementedError


def append_with_new_column(spark: Any, df: Any, path: str) -> Any:
    """Append ``df`` (which may include new columns) to the Delta table at ``path``.

    Enable schema evolution with ``mergeSchema`` set to ``'true'`` and return the
    updated Delta DataFrame.

    >>> 'extra_col' in append_with_new_column(spark, df_extra, path).columns
    True
    """
    raise NotImplementedError
