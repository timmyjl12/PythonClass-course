"""Grader for 101.11. Each test is named test_<exercise> or test_<exercise>__<detail>."""

import json
from shutil import copyfile

from pyclass import data


def test_count_lines(ex, tmp_path):
    p = tmp_path / "notes.txt"
    p.write_text("one\n\nthree", encoding="utf-8")
    assert ex.count_lines(p) == 3, (
        "count blank lines and the last line even without a final newline"
    )


def test_count_lines__empty(ex, tmp_path):
    p = tmp_path / "empty.txt"
    p.write_text("", encoding="utf-8")
    assert ex.count_lines(p) == 0, "an empty file should have 0 lines"


def test_read_stores(ex, tmp_path):
    path = copyfile(data.path("stores", size="tiny"), tmp_path / "stores.csv")
    rows = ex.read_stores(path)
    assert isinstance(rows, list) and len(rows) > 0
    assert isinstance(rows[0], dict)
    assert "store_id" in rows[0]
    assert any(r["store_id"] == "S000" for r in rows)
    assert all(isinstance(row["square_feet"], str) for row in rows), "keep CSV values as strings"


def test_read_stores__header_only(ex, tmp_path):
    path = tmp_path / "empty.csv"
    path.write_text("store_id,city\n", encoding="utf-8")
    assert ex.read_stores(path) == [], "headers describe columns, not a data row"


def test_write_summary_json(ex, tmp_path):
    out = tmp_path / "nested" / "summary.json"
    payload = {"orders": 400, "active": True}
    returned = ex.write_summary_json(payload, out)
    assert returned == out, "return the path where you wrote the JSON"
    assert out.exists(), "create parent folders so the file can be written"
    text = out.read_text(encoding="utf-8")
    assert json.loads(text) == payload
    assert '\n  "' in text, "write JSON with two spaces of indentation"
    assert ex.write_summary_json({}, out) == out
    assert json.loads(out.read_text(encoding="utf-8")) == {}, "replace the old summary"


def test_jsonl_event_counts(ex, tmp_path):
    p = tmp_path / "events.jsonl"
    p.write_text(
        '{"event_type": "page_view"}\n\n{"event_type": "purchase"}\n{"event_type": "page_view"}\n',
        encoding="utf-8",
    )
    assert ex.jsonl_event_counts(p) == {"page_view": 2, "purchase": 1}


def test_jsonl_event_counts__real_data(ex, tmp_path):
    path = copyfile(data.path("web_events", size="tiny"), tmp_path / "web_events.jsonl")
    counts = ex.jsonl_event_counts(path)
    assert isinstance(counts, dict)
    assert counts.get("page_view", 0) > 0
    assert counts.get("purchase", 0) > 0


def test_find_files(ex, tmp_path):
    (tmp_path / "b.csv").write_text("x", encoding="utf-8")
    (tmp_path / "a.csv").write_text("x", encoding="utf-8")
    (tmp_path / "notes.txt").write_text("x", encoding="utf-8")
    (tmp_path / "sub.csv").mkdir()
    assert ex.find_files(tmp_path, ".csv") == ["a.csv", "b.csv"]
    assert ex.find_files(tmp_path, "csv") == ["a.csv", "b.csv"]
    assert ex.find_files(tmp_path, "json") == [], "return an empty list when nothing matches"
