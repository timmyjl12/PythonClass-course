"""Locate the course repository and its well-known folders."""

from __future__ import annotations

import os
from pathlib import Path

MARKER = "curriculum.toml"


def repo_root() -> Path:
    """Return the course repo root.

    Order: ``PYCLASS_ROOT`` env var → the folder above ``src/`` (editable install) →
    the nearest parent of the current directory that contains ``curriculum.toml``.
    """
    env = os.environ.get("PYCLASS_ROOT")
    if env:
        return Path(env).resolve()
    here = Path(__file__).resolve().parents[2]
    if (here / MARKER).exists():
        return here
    for parent in [Path.cwd(), *Path.cwd().parents]:
        if (parent / MARKER).exists():
            return parent
    raise FileNotFoundError(
        f"Could not find the course folder (no {MARKER}). Run commands from inside the repo "
        "or set PYCLASS_ROOT."
    )


def data_root() -> Path:
    env = os.environ.get("PYCLASS_DATA_DIR")
    return Path(env).resolve() if env else repo_root() / "data"


def courses_root() -> Path:
    return repo_root() / "courses"


def workspace_root() -> Path:
    env = os.environ.get("PYCLASS_WORKSPACE")
    return Path(env).resolve() if env else repo_root() / "workspace"


def state_dir() -> Path:
    env = os.environ.get("PYCLASS_STATE_DIR")
    return Path(env).resolve() if env else repo_root() / ".course"


def build_root() -> Path:
    return repo_root() / "build"
