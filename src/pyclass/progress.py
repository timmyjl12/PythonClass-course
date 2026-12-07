"""Local learner progress, stored in .course/progress.json (gitignored, survives git pull)."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path

from .catalog import Catalog, Lesson
from .paths import state_dir


@dataclass
class LessonProgress:
    started: str | None = None
    completed: str | None = None
    hints_shown: int = 0
    checks: int = 0
    last_score: str | None = None  # e.g. "3/4"


@dataclass
class Progress:
    lessons: dict[str, LessonProgress] = field(default_factory=dict)

    # ---------------------------------------------------------------- persistence
    @staticmethod
    def file() -> Path:
        return state_dir() / "progress.json"

    @classmethod
    def load(cls) -> Progress:
        f = cls.file()
        if not f.exists():
            return cls()
        raw = json.loads(f.read_text(encoding="utf-8"))
        return cls(lessons={k: LessonProgress(**v) for k, v in raw.get("lessons", {}).items()})

    def save(self) -> None:
        f = self.file()
        f.parent.mkdir(parents=True, exist_ok=True)
        tmp = f.with_suffix(".tmp")
        tmp.write_text(
            json.dumps(
                {"lessons": {k: asdict(v) for k, v in self.lessons.items()}},
                indent=2,
                sort_keys=True,
            ),
            encoding="utf-8",
        )
        tmp.replace(f)

    # ---------------------------------------------------------------- mutations
    def of(self, lesson_id: str) -> LessonProgress:
        return self.lessons.setdefault(lesson_id, LessonProgress())

    def mark_started(self, lesson_id: str) -> None:
        p = self.of(lesson_id)
        p.started = p.started or _now()

    def record_check(self, lesson_id: str, passed: int, total: int) -> bool:
        """Record a grading run. Returns True if this run newly completed the lesson."""
        p = self.of(lesson_id)
        p.checks += 1
        p.last_score = f"{passed}/{total}"
        if total and passed == total and not p.completed:
            p.completed = _now()
            return True
        return False

    def mark_complete(self, lesson_id: str) -> None:
        p = self.of(lesson_id)
        p.started = p.started or _now()
        p.completed = p.completed or _now()

    def next_hint(self, lesson_id: str) -> int:
        p = self.of(lesson_id)
        p.hints_shown += 1
        return p.hints_shown

    def reset(self, lesson_id: str) -> None:
        self.lessons.pop(lesson_id, None)

    # ---------------------------------------------------------------- queries
    def is_done(self, lesson_id: str) -> bool:
        p = self.lessons.get(lesson_id)
        return bool(p and p.completed)

    def next_lesson(self, cat: Catalog) -> Lesson | None:
        """First incomplete lesson (catalog order) whose prerequisites are all complete."""
        for lesson in cat.lessons:
            if self.is_done(lesson.id):
                continue
            if all(self.is_done(p) for p in lesson.prerequisites):
                return lesson
        return None


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")
