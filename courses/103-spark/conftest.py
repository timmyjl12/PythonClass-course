"""103 graders share one SparkSession. Tests skip (and count as not passed) when Spark cannot start."""

from __future__ import annotations

import pytest

from pyclass.spark import get_spark, why_unavailable


@pytest.fixture(scope="session")
def spark():
    reason = why_unavailable()
    if reason:
        pytest.skip(reason)
    session = get_spark("pyclass-grader")
    if session is None:
        from pyclass import spark as _spark

        pytest.skip(f"Spark failed to start: {_spark.LAST_ERROR}")
    return session


@pytest.fixture(scope="session")
def spark_delta():
    reason = why_unavailable()
    if reason:
        pytest.skip(reason)
    session = get_spark("pyclass-grader-delta", delta=True)
    if session is None:
        from pyclass import spark as _spark

        pytest.skip(f"Spark with Delta failed to start: {_spark.LAST_ERROR}")
    return session
