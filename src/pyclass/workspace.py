"""Learner workspace: personal copies of exercise stubs under workspace/<lesson-id>/ (gitignored)."""

from __future__ import annotations

import shutil
from datetime import datetime
from pathlib import Path

from .catalog import Lesson
from .paths import workspace_root


def folder(lesson: Lesson) -> Path:
    return workspace_root() / lesson.id


def exercises_file(lesson: Lesson) -> Path:
    return folder(lesson) / "exercises.py"


def create(lesson: Lesson, force: bool = False) -> tuple[Path, bool]:
    """Copy the stub into the workspace. Never overwrites existing work unless ``force`` (then backs up).

    Returns (path, created_new).
    """
    dest = exercises_file(lesson)
    if dest.exists() and not force:
        return dest, False
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        backup(dest)
    shutil.copyfile(lesson.file("exercises.py"), dest)
    return dest, True


def backup(path: Path) -> Path:
    bak_dir = path.parent / ".bak"
    bak_dir.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    out = bak_dir / f"{path.stem}.{stamp}{path.suffix}"
    shutil.copy2(path, out)
    return out


def reset(lesson: Lesson) -> Path | None:
    """Restore the stub, backing up the learner's file first. Returns the backup path (if any)."""
    dest = exercises_file(lesson)
    bak = backup(dest) if dest.exists() else None
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(lesson.file("exercises.py"), dest)
    return bak
