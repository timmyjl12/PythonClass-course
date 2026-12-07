"""Course catalog: curriculum.toml + one lesson.toml per lesson. The single source of navigation (R2)."""

from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

from .paths import repo_root

LESSON_ID = re.compile(r"^\d{3}\.\d{2}$")
LESSON_DIR = re.compile(r"^(\d{2})_[a-z0-9_]+$")
REQUIRED_FILES = ("lesson.py", "lesson.toml")
GRADED_FILES = ("exercises.py", "solutions.py", "test_exercises.py")
GROUPS = {"core", "data", "web", "spark", "ai"}
EXPORTS = {"html", "wasm"}


@dataclass(frozen=True)
class Exercise:
    name: str
    hints: tuple[str, ...]


@dataclass(frozen=True)
class Lesson:
    id: str
    track: str
    dir: Path
    title: str
    minutes: int
    summary: str
    objectives: tuple[str, ...]
    prerequisites: tuple[str, ...]
    groups: tuple[str, ...]
    graded: bool
    exercises: tuple[Exercise, ...]
    export: str = "html"
    max_seconds: int = 120
    legacy: tuple[str, ...] = ()
    requires: tuple[str, ...] = ()  # external services, e.g. "java", "docker", "postgres"

    @property
    def slug(self) -> str:
        return self.dir.name

    @property
    def number(self) -> int:
        return int(self.id.split(".")[1])

    def file(self, name: str) -> Path:
        return self.dir / name

    def hints(self) -> list[tuple[str, str]]:
        """All hints in reveal order as (exercise, hint) pairs."""
        return [(ex.name, h) for ex in self.exercises for h in ex.hints]


@dataclass(frozen=True)
class Track:
    id: str
    dir: Path
    title: str
    summary: str
    lessons: tuple[Lesson, ...] = field(default=())


@dataclass(frozen=True)
class Catalog:
    title: str
    tracks: tuple[Track, ...]
    repo_url: str = ""  # public source repository (optional)
    branch: str = "main"

    @property
    def lessons(self) -> list[Lesson]:
        return [lesson for t in self.tracks for lesson in t.lessons]

    def get(self, lesson_id: str) -> Lesson:
        lid = normalise_id(lesson_id)
        for lesson in self.lessons:
            if lesson.id == lid:
                return lesson
        raise KeyError(f"No lesson {lesson_id!r}. Try `course list`.")

    def track(self, track_id: str) -> Track:
        for t in self.tracks:
            if t.id == track_id:
                return t
        raise KeyError(f"No track {track_id!r}")


def normalise_id(value: str) -> str:
    """Accept '101.4', '101.04', '101-04' and turn them into '101.04'."""
    m = re.fullmatch(r"\s*(\d{3})[.\-_ ](\d{1,2})\s*", value)
    if not m:
        raise KeyError(f"Lesson ids look like 101.04, got {value!r}")
    return f"{m.group(1)}.{int(m.group(2)):02d}"


class CatalogError(ValueError):
    """A lesson.toml could not be read. The message names the file."""


def _lesson(track_id: str, folder: Path) -> Lesson:
    toml_path = folder / "lesson.toml"
    try:
        meta = tomllib.loads(toml_path.read_text(encoding="utf-8"))
        return _build_lesson(track_id, folder, meta)
    except (tomllib.TOMLDecodeError, KeyError, ValueError, TypeError) as exc:
        hint = (
            " (tip: use 'single quotes' for strings containing backslashes)"
            if "escape" in str(exc)
            else ""
        )
        raise CatalogError(f"{toml_path}: {exc}{hint}") from exc


def _build_lesson(track_id: str, folder: Path, meta: dict) -> Lesson:
    exercises = tuple(
        Exercise(name=e["name"], hints=tuple(e.get("hints", ()))) for e in meta.get("exercises", [])
    )
    return Lesson(
        id=meta["id"],
        track=track_id,
        dir=folder,
        title=meta["title"],
        minutes=int(meta.get("minutes", 0)),
        summary=meta.get("summary", ""),
        objectives=tuple(meta.get("objectives", ())),
        prerequisites=tuple(meta.get("prerequisites", ())),
        groups=tuple(meta.get("groups", ("core",))),
        graded=bool(meta.get("graded", True)),
        exercises=exercises,
        export=meta.get("export", "html"),
        max_seconds=int(meta.get("max_seconds", 120)),
        legacy=tuple(meta.get("legacy", ())),
        requires=tuple(meta.get("requires", ())),
    )


def load(root: Path | None = None) -> Catalog:
    root = root or repo_root()
    cfg = tomllib.loads((root / "curriculum.toml").read_text(encoding="utf-8"))
    tracks = []
    for t in cfg["tracks"]:
        tdir = root / "courses" / t["dir"]
        lessons = tuple(
            _lesson(t["id"], d)
            for d in sorted(tdir.iterdir() if tdir.exists() else [])
            if d.is_dir() and (d / "lesson.toml").exists()
        )
        tracks.append(
            Track(id=t["id"], dir=tdir, title=t["title"], summary=t["summary"], lessons=lessons)
        )
    course = cfg["course"]
    return Catalog(
        title=course["title"],
        tracks=tuple(tracks),
        repo_url=course.get("repo_url", "").rstrip("/"),
        branch=course.get("branch", "main"),
    )


# ------------------------------------------------------------------------------ validation

PLANNED_COUNTS = {"000": 4, "101": 19, "102": 18, "103": 10, "104": 11}
# Lessons must read course data through pyclass.data: no legacy helpers/ files, no hard-coded data/<size>/ paths,
# and no absolute drive or home paths.
ADHOC_DATA = re.compile(
    r"""["'](?:[^"'\n]*helpers[/\\][^"'\n]*\.(?:xlsx|xlsm|csv|db|json|txt)"""
    r"""|[^"'\n]*\bdata[/\\](?:tiny|small|medium|large)[/\\][^"'\n]*"""
    r"""|[A-Za-z]:[/\\][^"'\n]*|/(?:home|Users|work)/[^"'\n]*)["']"""
)


def validate(cat: Catalog, coverage: bool = False) -> list[str]:
    """Return a list of problems (empty = valid). Implements V2."""
    problems: list[str] = []
    seen: dict[str, Path] = {}
    order = {lesson.id: i for i, lesson in enumerate(cat.lessons)}
    for track in cat.tracks:
        if track.dir.exists():
            for d in sorted(track.dir.iterdir()):
                if (
                    d.is_dir()
                    and not d.name.startswith((".", "_"))
                    and not (d / "lesson.toml").exists()
                ):
                    problems.append(f"{d}: orphan lesson folder (no lesson.toml)")
        for lesson in track.lessons:
            where = f"{lesson.id} ({lesson.slug})"
            if not LESSON_ID.match(lesson.id):
                problems.append(f"{where}: bad id format")
            if lesson.id in seen:
                problems.append(f"{where}: duplicate id (also {seen[lesson.id]})")
            seen[lesson.id] = lesson.dir
            m = LESSON_DIR.match(lesson.slug)
            if not lesson.id.startswith(track.id + "."):
                problems.append(f"{where}: id does not belong to track {track.id}")
            if not m or int(m.group(1)) != lesson.number:
                problems.append(f"{where}: folder must be NN_slug with NN == {lesson.number:02d}")
            needed = REQUIRED_FILES + (GRADED_FILES if lesson.graded else ())
            for f in needed:
                if not lesson.file(f).exists():
                    problems.append(f"{where}: missing {f}")
            for pre in lesson.prerequisites:
                if pre not in order:
                    problems.append(f"{where}: unknown prerequisite {pre}")
                elif order[pre] >= order[lesson.id]:
                    problems.append(f"{where}: prerequisite {pre} must come earlier")
            for g in lesson.groups:
                if g not in GROUPS:
                    problems.append(f"{where}: unknown group {g!r}")
            if lesson.export not in EXPORTS:
                problems.append(f"{where}: export must be one of {sorted(EXPORTS)}")
            if lesson.graded and not lesson.exercises:
                problems.append(f"{where}: graded lesson declares no [[exercises]]")
            for ex in lesson.exercises:
                if not ex.name.isidentifier():
                    problems.append(
                        f"{where}: exercise name {ex.name!r} must be a Python identifier "
                        "(tests are matched as test_<name>)"
                    )
                if len(ex.hints) < 2:
                    problems.append(f"{where}: exercise {ex.name} needs at least 2 hints")
            if coverage:
                if len(lesson.objectives) < 3:
                    problems.append(f"{where}: needs at least 3 objectives")
                if lesson.minutes <= 0:
                    problems.append(f"{where}: minutes not set")
                for f in ("lesson.py", "solutions.py", "exercises.py"):
                    p = lesson.file(f)
                    if p.exists() and ADHOC_DATA.search(p.read_text(encoding="utf-8")):
                        problems.append(
                            f"{where}: {f} uses an ad-hoc helpers/ data path; use pyclass.data"
                        )
    if coverage:
        declared = {t.id: t for t in cat.tracks}
        for track_id, want in PLANNED_COUNTS.items():
            track = declared.get(track_id)
            if track is None:
                problems.append(
                    f"track {track_id}: missing from curriculum.toml (planned {want} lessons)"
                )
            elif len(track.lessons) != want:
                problems.append(f"track {track_id}: {len(track.lessons)}/{want} lessons present")
    return problems
