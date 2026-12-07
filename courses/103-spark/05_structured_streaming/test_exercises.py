"""Grader for 103.05 — Structured Streaming."""

from __future__ import annotations

import json
from pathlib import Path

from pyclass import data


def _write_sample_events(input_dir: Path, count: int = 80) -> list[dict]:
    """Copy the first ``count`` lines from tiny web_events into ``input_dir``."""
    src = data.path("web_events", size="tiny", fmt="jsonl")
    lines = src.read_text(encoding="utf-8").splitlines()[:count]
    (input_dir / "batch_01.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return [json.loads(line) for line in lines]


def test_event_schema(ex):
    from pyspark.sql.types import StringType, StructType

    schema = ex.event_schema()
    assert isinstance(schema, StructType)
    assert all(isinstance(f.dataType, StringType) and f.nullable for f in schema.fields), (
        "Declare each JSONL field as a nullable string."
    )
    names = [f.name for f in schema.fields]
    assert names == [
        "event_id",
        "session_id",
        "event_ts",
        "ingested_ts",
        "customer_id",
        "event_type",
        "product_id",
        "page",
        "device",
        "referrer",
    ], f"Unexpected schema fields: {names}"


def test_stream_event_counts(ex, spark, tmp_path):
    in_dir = tmp_path / "in"
    in_dir.mkdir()
    out_dir = tmp_path / "out"
    chk_dir = tmp_path / "chk"

    events = [
        {
            "event_id": f"E{i}",
            "session_id": "S1",
            "event_ts": ts,
            "ingested_ts": ts,
            "customer_id": None,
            "event_type": et,
            "product_id": None,
            "page": "/",
            "device": "desktop",
            "referrer": "direct",
        }
        for i, (ts, et) in enumerate(
            [
                ("2024-01-01T10:05:00", "page_view"),
                ("2024-01-01T10:15:00", "page_view"),
                ("2024-01-01T10:20:00", "product_view"),
                # Advance watermark past 10:00-11:00 window so append mode emits it
                ("2024-01-01T12:30:00", "page_view"),
            ]
        )
    ]
    (in_dir / "b1.jsonl").write_text(
        "\n".join(json.dumps(e) for e in events) + "\n", encoding="utf-8"
    )

    result = ex.stream_event_counts(spark, str(in_dir), str(out_dir), str(chk_dir))
    assert result.columns == ["window_start", "window_end", "event_type", "event_count"]
    rows = {
        (str(r.window_start), str(r.window_end), r.event_type): r.event_count
        for r in result.collect()
    }
    start, end = "2024-01-01 10:00:00", "2024-01-01 11:00:00"
    assert rows == {(start, end, "page_view"): 2, (start, end, "product_view"): 1}, (
        f"The watermark closes the 10:00–11:00 window only; got {rows}."
    )
    assert (chk_dir / "offsets").is_dir(), "Use the given checkpoint directory."


def test_stream_filter_purchases(ex, spark, tmp_path):
    in_dir = tmp_path / "in"
    in_dir.mkdir()
    out_dir = tmp_path / "out"
    chk_dir = tmp_path / "chk"

    records = _write_sample_events(in_dir, count=120)
    expected = sorted(r["event_id"] for r in records if r["event_type"] == "purchase")
    result = ex.stream_filter_purchases(spark, str(in_dir), str(out_dir), str(chk_dir))
    assert sorted(r.event_id for r in result.select("event_id").collect()) == expected, (
        "Output all and only the purchase events from the landing file."
    )
    resumed = ex.stream_filter_purchases(spark, str(in_dir), str(out_dir), str(chk_dir))
    assert resumed.count() == len(expected), "The checkpoint prevents processing old files again."


def test_stream_filter_purchases__empty_match(ex, spark, tmp_path):
    in_dir = tmp_path / "in"
    in_dir.mkdir()
    out_dir = tmp_path / "out"
    chk_dir = tmp_path / "chk"

    rec = {
        "event_id": "E1",
        "session_id": "S1",
        "event_ts": "2024-01-01T10:00:00",
        "ingested_ts": "2024-01-01T10:00:05",
        "customer_id": None,
        "event_type": "page_view",
        "product_id": None,
        "page": "/",
        "device": "mobile",
        "referrer": "search",
    }
    (in_dir / "only_views.jsonl").write_text(json.dumps(rec) + "\n", encoding="utf-8")

    result = ex.stream_filter_purchases(spark, str(in_dir), str(out_dir), str(chk_dir))
    assert result.count() == 0
