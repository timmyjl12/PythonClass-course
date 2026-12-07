"""Concurrent first-use of a dataset size generates it exactly once and nobody reads half-written files."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest


def test_parallel_ensure_is_safe(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PYCLASS_DATA_DIR", str(tmp_path))
    code = "from pyclass import data; df = data.load('orders', size='tiny'); print(len(df))"
    procs = [
        subprocess.Popen([sys.executable, "-c", code], stdout=subprocess.PIPE, text=True)
        for _ in range(4)
    ]
    outs = [p.communicate(timeout=300)[0].strip() for p in procs]
    assert all(p.returncode == 0 for p in procs)
    assert outs == ["400"] * 4
    assert not list(tmp_path.glob(".*.lock"))
