"""101.11 · Files, pathlib, CSV & JSON — reference solutions."""

import csv
import json
from collections import Counter
from pathlib import Path
from typing import Any


def count_lines(path: Path | str) -> int:
    with Path(path).open(encoding="utf-8") as f:
        return sum(1 for _ in f)


def read_stores(path: Path | str) -> list[dict[str, str]]:
    with Path(path).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write_summary_json(data: dict[str, Any], path: Path | str) -> Path:
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, sort_keys=True)
    return out


def jsonl_event_counts(path: Path | str) -> dict[str, int]:
    counts: Counter[str] = Counter()
    with Path(path).open(encoding="utf-8") as f:
        for line in f:
            stripped = line.strip()
            if not stripped:
                continue
            record = json.loads(stripped)
            counts[record["event_type"]] += 1
    return dict(counts)


def find_files(folder: Path | str, suffix: str) -> list[str]:
    ext = suffix if suffix.startswith(".") else f".{suffix}"
    return sorted(p.name for p in Path(folder).iterdir() if p.is_file() and p.suffix == ext)
