"""Reference solutions for 103.04 — Delta Lake."""

from __future__ import annotations

from typing import Any

from delta.tables import DeltaTable


def write_and_read_delta(spark: Any, df: Any, path: str) -> Any:
    """Write ``df`` as a Delta table (overwrite) and read it back."""
    df.write.format("delta").mode("overwrite").save(path)
    return spark.read.format("delta").load(path)


def upsert_delta(spark: Any, target_path: str, updates_df: Any, key_col: str) -> Any:
    """Merge ``updates_df`` into the Delta table at ``target_path`` on ``key_col``."""
    target = DeltaTable.forPath(spark, target_path)
    (
        target.alias("t")
        .merge(updates_df.alias("s"), f"t.{key_col} = s.{key_col}")
        .whenMatchedUpdateAll()
        .whenNotMatchedInsertAll()
        .execute()
    )
    return spark.read.format("delta").load(target_path)


def read_version(spark: Any, path: str, version: int) -> Any:
    """Read a specific historical version of a Delta table."""
    return spark.read.format("delta").option("versionAsOf", version).load(path)


def append_with_new_column(spark: Any, df: Any, path: str) -> Any:
    """Append ``df`` to the Delta table at ``path`` allowing schema evolution."""
    df.write.format("delta").mode("append").option("mergeSchema", "true").save(path)
    return spark.read.format("delta").load(path)
