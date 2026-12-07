"""101.11 · Files, pathlib, CSV & JSON — exercises.

Work in workspace/101.11/exercises.py (created by `uv run course start 101.11`).
Replace each `raise NotImplementedError` with your code, then run `uv run course check 101.11`.
"""

from pathlib import Path
from typing import Any


def count_lines(path: Path | str) -> int:
    r"""Return the number of lines in the UTF-8 text file at ``path``.

    An empty file has ``0`` lines.

    >>> from tempfile import TemporaryDirectory
    >>> with TemporaryDirectory() as folder:
    ...     notes = Path(folder) / "notes.txt"
    ...     _ = notes.write_text("one\ntwo", encoding="utf-8")
    ...     count_lines(notes)
    2
    """
    raise NotImplementedError


def read_stores(path: Path | str) -> list[dict[str, str]]:
    r"""Read a stores CSV file at ``path`` using ``csv.DictReader`` and return the rows.

    Keep CSV values as strings. Use the header row for dictionary keys.

    >>> from tempfile import TemporaryDirectory
    >>> with TemporaryDirectory() as folder:
    ...     stores = Path(folder) / "stores.csv"
    ...     _ = stores.write_text("store_id,city\nS001,Boston\n", encoding="utf-8")
    ...     read_stores(stores)
    [{'store_id': 'S001', 'city': 'Boston'}]
    """
    raise NotImplementedError


def write_summary_json(data: dict[str, Any], path: Path | str) -> Path:
    """Write ``data`` as pretty-printed UTF-8 JSON (``indent=2``) to ``path`` and return ``Path(path)``.

    Create parent directories if they do not exist.

    >>> from tempfile import TemporaryDirectory
    >>> with TemporaryDirectory() as folder:
    ...     write_summary_json({"orders": 400}, Path(folder) / "summary.json").name
    'summary.json'
    """
    raise NotImplementedError


def jsonl_event_counts(path: Path | str) -> dict[str, int]:
    r"""Count occurrences of each ``event_type`` in a JSONL file at ``path``.

    Skip blank lines. Return a plain ``dict`` mapping ``event_type`` to its count.

    >>> from tempfile import TemporaryDirectory
    >>> with TemporaryDirectory() as folder:
    ...     events = Path(folder) / "events.jsonl"
    ...     _ = events.write_text('{"event_type":"purchase"}\n', encoding="utf-8")
    ...     jsonl_event_counts(events)
    {'purchase': 1}
    """
    raise NotImplementedError


def find_files(folder: Path | str, suffix: str) -> list[str]:
    """Return sorted file names (not full paths) directly in ``folder`` with the given file extension.

    Accept ``suffix`` with or without a leading dot (e.g. ``".csv"`` or ``"csv"``).
    Ignore subdirectories.

    >>> from tempfile import TemporaryDirectory
    >>> with TemporaryDirectory() as folder:
    ...     (Path(folder) / "stores.csv").touch()
    ...     find_files(folder, ".csv")
    ['stores.csv']
    """
    raise NotImplementedError
