"""Smoke test used by `course docker` / CI: Spark + Delta can start, write and read."""

import tempfile

from pyclass.spark import get_spark, why_unavailable

reason = why_unavailable()
if reason:
    raise SystemExit(f"spark unavailable: {reason}")
spark = get_spark("smoke", delta=True)
if spark is None:
    raise SystemExit("spark failed to start")
path = tempfile.mkdtemp() + "/t"
spark.range(3).write.format("delta").save(path)
from delta.tables import DeltaTable  # noqa: E402

history = DeltaTable.forPath(spark, path).history().select("version", "operation").collect()
print("spark", spark.version, "delta history", [(r.version, r.operation) for r in history])
