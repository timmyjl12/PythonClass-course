import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import json
    import os
    import tempfile
    from itertools import islice
    from pathlib import Path

    import marimo as mo

    from pyclass import data
    from pyclass import lesson as L
    from pyclass.spark import get_spark, why_unavailable

    return L, Path, data, get_spark, islice, json, mo, os, tempfile, why_unavailable


@app.cell
def _(L):
    L.header("103.05")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Data that never stops arriving

    Batch jobs process a fixed snapshot of files once a day or once an hour. **Structured Streaming** treats
    a stream of arriving data as an **unbounded table** — new rows are simply appended to the bottom.

    You write the *exact same* DataFrame transformations (`filter`, `groupBy`, `window`), and Spark runs them
    incrementally in **micro-batches**, tracking progress in a **checkpoint** directory.
    """)
    return


@app.cell
def _(L, get_spark, mo, why_unavailable):
    spark = get_spark("103-05-streaming")
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    print(f"Spark {spark.version} ready for Structured Streaming")
    return (spark,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 1 · Simulating a file stream with Harbor `web_events`

    Harbor's `web_events` table is stored as **JSON Lines** (`.jsonl`). About 3% of events have an
    `ingested_ts` that is 10 minutes to 6 hours later than `event_ts` — realistic **late-arriving data**.

    Let's copy the first 600 events into two files in a temporary **landing folder**. Sort them by `ingested_ts`
    to simulate their arrival order. Spark will process one file per batch.
    """)
    return


@app.cell
def _(L, Path, data, islice, json, mo, os, spark, tempfile, why_unavailable):
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))

    stream_temp = tempfile.TemporaryDirectory(prefix="pyclass-stream-")
    _landing = Path(stream_temp.name) / "landing"
    _landing.mkdir()

    _src = data.path("web_events", size="small", fmt="jsonl")
    with _src.open(encoding="utf-8") as _f:
        _lines = sorted(islice(_f, 600), key=lambda line: json.loads(line)["ingested_ts"])

    for _index, _batch in enumerate((_lines[:300], _lines[300:]), start=1):
        _path = _landing / f"batch_{_index:02d}.jsonl"
        _path.write_text("".join(_batch), encoding="utf-8")
        # The file source uses modification times to order files.
        os.utime(_path, (_index, _index))
    print(f"Copied {len(_lines)} events into two landing files.")
    return (stream_temp,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 2 · Explicit schema for `readStream`

    File-based streams require an **explicit schema** (Spark does not infer schemas on streams by default,
    because the first file might be missing optional fields or have different types).
    """)
    return


@app.cell
def _(L, mo, spark, why_unavailable):
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    from pyspark.sql.types import StringType, StructField, StructType

    web_schema = StructType(
        [
            StructField("event_id", StringType(), True),
            StructField("session_id", StringType(), True),
            StructField("event_ts", StringType(), True),
            StructField("ingested_ts", StringType(), True),
            StructField("customer_id", StringType(), True),
            StructField("event_type", StringType(), True),
            StructField("product_id", StringType(), True),
            StructField("page", StringType(), True),
            StructField("device", StringType(), True),
            StructField("referrer", StringType(), True),
        ]
    )
    print(f"Schema has {len(web_schema.fields)} fields")
    return (web_schema,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 3 · Watermarks, windows & `trigger(availableNow=True)`

    Three concepts make streaming production-ready:

    1. **Watermark (`withWatermark`)** — a moving cutoff based on the latest `event_ts` Spark has seen minus
       the delay, here one hour. Spark can discard records that arrive after their window has closed.
    2. **Windowed aggregation (`F.window`)** — groups events into fixed, non-overlapping buckets. In append mode,
       Spark writes a window only once the watermark reaches its end. Each count is final when written.
    3. **`trigger(availableNow=True)`** — processes the files already available at start, then stops. The newest
       windows may still be open. Wall-clock time alone does not advance the event-time watermark.
    """)
    return


@app.cell
def _(L, Path, mo, spark, stream_temp, web_schema, why_unavailable):
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    from pyspark.sql import functions as F

    _root = Path(stream_temp.name)
    _landing, _output, _checkpoint = (_root / name for name in ("landing", "output", "checkpoint"))
    raw_stream = (
        spark.readStream.schema(web_schema).option("maxFilesPerTrigger", 1).json(str(_landing))
    )

    windowed = (
        raw_stream.withColumn("event_ts", F.to_timestamp("event_ts"))
        .withWatermark("event_ts", "1 hour")
        .groupBy(F.window("event_ts", "1 hour").alias("w"), "event_type")
        .agg(F.count("*").alias("event_count"))
        .select(
            F.col("w.start").alias("window_start"),
            F.col("w.end").alias("window_end"),
            "event_type",
            "event_count",
        )
    )

    _query = (
        windowed.writeStream.outputMode("append")
        .format("parquet")
        .option("checkpointLocation", str(_checkpoint))
        .trigger(availableNow=True)
        .start(str(_output))
    )
    _query.awaitTermination()

    print("Input rows by micro-batch:", [p["numInputRows"] for p in _query.recentProgress])
    print("Final watermark:", _query.lastProgress["eventTime"]["watermark"])
    _result = spark.read.parquet(str(_output))
    _result.orderBy("window_start", "event_type").show(8, truncate=False)
    checkpoint_files = sorted(p.name for p in _checkpoint.iterdir() if not p.name.startswith("."))
    return (checkpoint_files,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 4 · Checkpoints & incremental runs

    If you drop a new file (`batch_03.jsonl`) into `landing/` and re-run the exact same query with the same
    `checkpointLocation`, Spark **only processes `batch_03.jsonl`** — it remembers `batch_01` and `batch_02`
    in the checkpoint metadata.

    A checkpoint keeps track of input files and in-progress counts. Resetting it makes inputs eligible for replay.
    Start with a fresh output directory too when you want a full replay.
    """)
    return


@app.cell
def _(L, checkpoint_files, mo, spark, why_unavailable):
    mo.stop(spark is None, L.skipped(why_unavailable() or "Spark unavailable"))
    print("Checkpoint entries:", ", ".join(checkpoint_files))
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 5 · Auto Loader on Databricks (`cloudFiles`)

    Locally we used `spark.readStream.json(path)`. On Databricks, **Auto Loader** replaces that with
    `format("cloudFiles")`:

    ```python
    stream_df = (
        spark.readStream
        .format("cloudFiles")
        .option("cloudFiles.format", "json")
        .option("cloudFiles.schemaLocation", schema_dir)
        .load(landing_dir)
    )
    ```

    Set `schema_dir` and `landing_dir` to locations in your workspace, separate from the query checkpoint.
    Auto Loader can use cloud file notifications instead of listing directories. It can infer and evolve schemas
    and keep unexpected fields in a `_rescued_data` column. The local Spark file source does not support `cloudFiles`.
    """)
    return


@app.cell
def _(L):
    q = L.quiz(
        "Why does Structured Streaming require a watermark for append-mode windowed aggregations?",
        [
            "To compress Parquet files on disk",
            "So Spark knows when a time window is complete and can emit the final result and drop state",
            "To replace the checkpoint directory",
        ],
        answer="So Spark knows when a time window is complete and can emit the final result and drop state",
        why=(
            "Without a watermark, Spark would have to keep every window's state in memory forever "
            "in case a late event arrives."
        ),
    )
    q.ui
    return (q,)


@app.cell
def _(q):
    q.feedback()
    return


@app.cell
def _(L):
    L.mistakes(
        [
            (
                "Forgetting `checkpointLocation` on `writeStream`",
                "Every production stream needs a persistent checkpoint directory for fault tolerance and exactly-once processing.",
            ),
            (
                "Using `outputMode('append')` on a windowed aggregation without `withWatermark`",
                "Spark raises an AnalysisException — add `.withWatermark('event_ts', '1 hour')` before `.groupBy(F.window(...))`.",
            ),
            (
                "Calling `.start()` without `.awaitTermination()` in a script or test",
                "With `trigger(availableNow=True)`, always call `query.awaitTermination()` before reading the output path.",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("103.05")
    return


if __name__ == "__main__":
    app.run()
