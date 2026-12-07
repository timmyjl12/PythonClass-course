"""V2 — catalog validation (delta R2/R9)."""

from __future__ import annotations

from pathlib import Path

import pytest

from pyclass import catalog


def test_real_catalog_is_valid() -> None:
    assert catalog.validate(catalog.load()) == []


@pytest.mark.parametrize(
    "raw,expected", [("101.4", "101.04"), ("101-04", "101.04"), (" 102.10 ", "102.10")]
)
def test_normalise_id(raw: str, expected: str) -> None:
    assert catalog.normalise_id(raw) == expected


def test_normalise_id_rejects_garbage() -> None:
    with pytest.raises(KeyError):
        catalog.normalise_id("lists")


def test_mini_repo_valid(mini_repo: Path) -> None:
    cat = catalog.load(mini_repo)
    assert [x.id for x in cat.lessons] == ["101.01", "101.02", "101.03"]
    assert catalog.validate(cat) == []


def _toml(folder: Path) -> Path:
    return folder / "lesson.toml"


def test_detects_bad_prerequisite_order(mini_repo: Path) -> None:
    first = mini_repo / "courses" / "101-fundamentals" / "01_lesson1"
    text = (
        _toml(first)
        .read_text(encoding="utf-8")
        .replace("prerequisites = []", 'prerequisites = ["101.03"]')
    )
    _toml(first).write_text(text, encoding="utf-8")
    problems = catalog.validate(catalog.load(mini_repo))
    assert any("must come earlier" in p for p in problems)


def test_detects_missing_file_orphan_and_duplicate(mini_repo: Path) -> None:
    track = mini_repo / "courses" / "101-fundamentals"
    (track / "02_lesson2" / "solutions.py").unlink()
    (track / "09_orphan").mkdir()
    third = _toml(track / "03_lesson3")
    third.write_text(
        third.read_text(encoding="utf-8").replace('id = "101.03"', 'id = "101.01"'),
        encoding="utf-8",
    )
    problems = "\n".join(catalog.validate(catalog.load(mini_repo)))
    assert "missing solutions.py" in problems
    assert "orphan lesson folder" in problems
    assert "duplicate id" in problems


def test_detects_short_hints_and_coverage(mini_repo: Path) -> None:
    lesson = _toml(mini_repo / "courses" / "101-fundamentals" / "01_lesson1")
    text = lesson.read_text(encoding="utf-8")
    text = text.replace('    "Negative slices count from the end of the list.",\n', "")
    lesson.write_text(text, encoding="utf-8")
    problems = catalog.validate(catalog.load(mini_repo), coverage=True)
    assert any("needs at least 2 hints" in p for p in problems)
    assert any("1/" not in p and "lessons present" in p for p in problems)


def test_flags_adhoc_helper_paths(mini_repo: Path) -> None:
    lesson_py = mini_repo / "courses" / "101-fundamentals" / "01_lesson1" / "lesson.py"
    lesson_py.write_text(
        lesson_py.read_text(encoding="utf-8") + '\nX = "../helpers/safety__data.xlsx"\n',
        encoding="utf-8",
    )
    problems = catalog.validate(catalog.load(mini_repo), coverage=True)
    assert any("ad-hoc helpers/ data path" in p for p in problems)
