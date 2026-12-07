import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo

    from pyclass import data
    from pyclass import lesson as L

    return L, data, mo


@app.cell
def _(L):
    L.header("101.11")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Modern paths with `pathlib`

    A **path** is the address of a file or folder on your computer. Instead of gluing path strings
    together with `/` or `\`, Python's `pathlib.Path` handles Windows, macOS, and Linux for you.
    Use the `/` operator to join path parts cleanly.
    """)
    return


@app.cell
def _():
    import tempfile
    from pathlib import Path
    from shutil import copyfile

    with tempfile.TemporaryDirectory() as _tmp:
        _folder = Path(_tmp)
        _report = _folder / "stores.csv"
        print("Folder exists?", _folder.exists())
        print("Report exists?", _report.exists())
        print("Name:", _report.name, "| stem:", _report.stem, "| suffix:", _report.suffix)
    return Path, copyfile, tempfile


@app.cell
def _(mo):
    mo.md(r"""
    ## Reading & writing text safely

    For small files, `Path.read_text(encoding="utf-8")` and `Path.write_text(..., encoding="utf-8")`
    are one-liners. Always pass `encoding="utf-8"` so accented characters and symbols work the same
    way on Windows and Linux.

    `TemporaryDirectory()` creates a folder and cleans it up when you leave the `with` block.
    Try writing reports there first. `write_text` replaces existing contents; use append mode
    (`"a"`) when you want to add to the end. The first copy below stages the bundled sample in
    the temporary folder so we can work on it without changing the original.
    """)
    return


@app.cell
def _(Path, copyfile, tempfile):
    with tempfile.TemporaryDirectory() as _tmp:
        _sample = Path(_tmp) / "sample.txt"
        copyfile(Path(__file__).with_name("sample.txt"), _sample)
        print("Sample contents:", _sample.read_text(encoding="utf-8"))

        _out = Path(_tmp) / "notes.txt"
        _out.write_text("Harbor Goods – daily log\n", encoding="utf-8")
        with _out.open("a", encoding="utf-8") as _file:
            _file.write("Checked store count\n")
        print(_out.read_text(encoding="utf-8"))
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## `with open(...)` and reading line by line

    For large files, reading the entire file into memory at once can be slow or wasteful.
    A `with` block (a **context manager**) opens the file and guarantees Python closes it when
    the block ends — even if an error happens. Looping over the file object reads one line at a time.
    To find warnings only, filter the lines as you read them.
    """)
    return


@app.cell
def _(Path, tempfile):
    with tempfile.TemporaryDirectory() as _tmp:
        _log = Path(_tmp) / "events.log"
        _log.write_text("INFO started\nWARN low stock\nINFO finished\n", encoding="utf-8")

        with open(_log, encoding="utf-8") as _f:
            for _lineno, _line in enumerate(_f, start=1):
                if _line.startswith("WARN"):
                    print(f"line {_lineno}: {_line.rstrip()}")

        try:
            (Path(_tmp) / "missing.log").read_text(encoding="utf-8")
        except FileNotFoundError:
            print("No missing.log in the temporary folder")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Listing files with `glob`

    `folder.glob("*.csv")` yields every matching path in `folder`. Pair it with `sorted(...)`
    when you want deterministic order across operating systems.
    """)
    return


@app.cell
def _(Path, tempfile):
    with tempfile.TemporaryDirectory() as _tmp:
        _root = Path(_tmp)
        for _name in ["orders.csv", "stores.csv", "notes.txt"]:
            (_root / _name).write_text("demo", encoding="utf-8")
        _csvs = sorted(p.name for p in _root.glob("*.csv"))
        print("CSV files found:", _csvs)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## CSV files: `csv.DictReader` and `csv.DictWriter`

    A **CSV** (Comma-Separated Values) file stores a table as plain text. `csv.DictReader` turns
    each row into a dictionary keyed by the column header. Values come back as strings, even
    when they look like numbers. `csv.DictWriter` does the reverse; `fieldnames` gives the output
    column order. Pass `newline=""` when opening a CSV so the `csv` module handles line endings.
    We stage a copy of Harbor's `data.path("stores")` before reading and exporting it.
    """)
    return


@app.cell
def _(Path, copyfile, data, tempfile):
    import csv

    with tempfile.TemporaryDirectory() as _tmp:
        _stores = Path(_tmp) / "stores.csv"
        copyfile(data.path("stores", size="tiny"), _stores)
        with _stores.open(encoding="utf-8", newline="") as _f:
            store_rows = list(csv.DictReader(_f))

        print("Total stores:", len(store_rows))
        _copy_path = Path(_tmp) / "stores_subset.csv"
        _fields = ["store_id", "city", "state"]
        with _copy_path.open("w", encoding="utf-8", newline="") as _out:
            _writer = csv.DictWriter(_out, fieldnames=_fields)
            _writer.writeheader()
            for _r in store_rows[:2]:
                _writer.writerow({k: _r[k] for k in _fields})
        print("Wrote CSV preview:\n" + _copy_path.read_text(encoding="utf-8").strip())
    return (store_rows,)


@app.cell
def _(mo):
    mo.md(r"""
    ## JSON: save a structured summary

    **JSON** (JavaScript Object Notation) can represent nested dictionaries and lists. Use
    `json.dump` to write to a file and `json.load` to read from one. Use `json.dumps` and
    `json.loads` when working with strings instead of open files.
    """)
    return


@app.cell
def _(Path, store_rows, tempfile):
    import json

    with tempfile.TemporaryDirectory() as _tmp:
        _summary_path = Path(_tmp) / "summary.json"
        _summary = {"store_count": len(store_rows), "online_store": "S000"}
        with _summary_path.open("w", encoding="utf-8") as _f:
            json.dump(_summary, _f, indent=2)
        with _summary_path.open(encoding="utf-8") as _f:
            _loaded = json.load(_f)
        print("Summary read back from JSON:", _loaded)
    return (json,)


@app.cell
def _(mo):
    mo.md(r"""
    ## JSONL: read one event per line

    **JSONL** (JSON Lines) stores one JSON value per line. In Harbor's `web_events` file, each
    value is an object describing an event, such as a page view or a purchase. Parse one line
    at a time with `json.loads`. Below, pick an event type to see its share of the traffic.
    """)
    return


@app.cell
def _(Path, copyfile, data, json, tempfile):
    from collections import Counter

    _counts: Counter[str] = Counter()
    with tempfile.TemporaryDirectory() as _tmp:
        _events_path = Path(_tmp) / "web_events.jsonl"
        copyfile(data.path("web_events", size="tiny"), _events_path)
        with _events_path.open(encoding="utf-8") as _f:
            for _line in _f:
                _counts[json.loads(_line)["event_type"]] += 1
    event_counts = dict(_counts)
    print("Web event counts:", event_counts)
    return (event_counts,)


@app.cell
def _(event_counts, mo):
    event_picker = mo.ui.dropdown(
        options=sorted(event_counts.keys()),
        value=sorted(event_counts.keys())[0],
        label="Inspect web event type",
    )
    event_picker
    return (event_picker,)


@app.cell
def _(event_counts, event_picker, mo):
    _total = sum(event_counts.values())
    _n = event_counts[event_picker.value]
    _pct = (_n / _total * 100) if _total else 0.0
    mo.md(f"`{event_picker.value}`: **{_n}** events ({_pct:.1f}% of {_total} total)")
    return


@app.cell
def _(L):
    q1 = L.quiz(
        "Why should you pass `newline=''` when opening a CSV file for `csv.DictReader` or `csv.DictWriter`?",
        [
            "To remove all blank lines from the file",
            "So the csv module handles line endings consistently across OSes",
            "Because Python refuses to open .csv files without it",
        ],
        answer="So the csv module handles line endings consistently across OSes",
        why="On Windows, omitting `newline=''` can cause `csv.DictWriter` to insert extra blank lines between rows.",
    )
    q1.ui
    return (q1,)


@app.cell
def _(q1):
    q1.feedback()
    return


@app.cell
def _(L):
    q2 = L.quiz(
        "How does JSONL differ from a regular JSON file?",
        [
            "JSONL stores one independent JSON object per line",
            "JSONL only supports lists of numbers",
            "JSONL is compressed binary data",
        ],
        answer="JSONL stores one independent JSON object per line",
        why="Because each line is a complete JSON object, you can read or append one record at a time.",
    )
    q2.ui
    return (q2,)


@app.cell
def _(q2):
    q2.feedback()
    return


@app.cell
def _(L):
    L.mistakes(
        [
            (
                "Forgetting `encoding='utf-8'` on Windows",
                "the default can vary by machine. Specify `encoding='utf-8'` for UTF-8 files",
            ),
            (
                "Hardcoding a path that only exists on your computer",
                "use `pathlib.Path` relative to your project or `tempfile.TemporaryDirectory()`",
            ),
            (
                "Calling `json.load(file)` on a `.jsonl` file",
                "`json.load` expects one JSON document; loop over lines and call `json.loads(line)` instead",
            ),
            (
                "Opening files without `with`",
                "a `with` block guarantees the file is closed even when an exception occurs",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("101.11")
    return


if __name__ == "__main__":
    app.run()
