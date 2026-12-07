"""Local SparkSession for the 103 lessons. It never raises: it returns None when Spark cannot start."""

from __future__ import annotations

import os
import shutil
import tempfile
from functools import cache
from typing import Any


def why_unavailable() -> str | None:
    """Return a human-readable reason Spark cannot run here, or None if it should work."""
    try:
        import pyspark  # noqa: F401
    except ImportError:
        return "pyspark is not installed. Run `uv sync --group spark`."
    if not (shutil.which("java") or os.environ.get("JAVA_HOME")):
        return "Java is not installed. Install Java 17 (https://adoptium.net) and restart your terminal."
    if os.name == "nt" and not os.environ.get("HADOOP_HOME"):
        # Spark can read on native Windows but cannot write files without Hadoop's winutils.exe.
        return (
            "Spark cannot write files on native Windows without Hadoop winutils. Run the 103 lessons in "
            "WSL2 (recommended), with `course docker 103`, or on Databricks Free Edition. See 103.01."
        )
    return None


@cache
def get_spark(app_name: str = "pyclass", delta: bool = False) -> Any | None:
    """A small local session: 2 cores, UTC, 4 shuffle partitions, no UI, temp warehouse.

    With ``delta=True`` the Delta Lake extensions are configured (needs the ``delta-spark`` package).
    Returns None when Spark is unavailable, so lessons can show a skip message instead of crashing.
    """
    if why_unavailable():
        return None
    from pyspark.sql import SparkSession

    warehouse = tempfile.mkdtemp(prefix="pyclass-spark-")
    builder = (
        SparkSession.builder.appName(app_name)
        .master("local[2]")
        .config("spark.sql.session.timeZone", "UTC")
        .config("spark.sql.shuffle.partitions", "4")
        .config("spark.ui.enabled", "false")
        .config("spark.sql.warehouse.dir", warehouse)
        .config("spark.driver.memory", "2g")
        .config("spark.sql.adaptive.enabled", "true")
    )
    try:
        if delta:
            from delta import configure_spark_with_delta_pip

            builder = builder.config(
                "spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension"
            ).config(
                "spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog"
            )
            builder = configure_spark_with_delta_pip(builder)
        spark = builder.getOrCreate()
    except Exception:
        return None
    spark.sparkContext.setLogLevel("ERROR")
    return spark
