"""V4/V5 — grader contract, workspace safety and progress logic (delta R4/R5)."""

from __future__ import annotations

import shutil
from pathlib import Path

from pyclass import catalog, grader, workspace
from pyclass.progress import Progress


def test_grader_solution_passes_stub_fails() -> None:
    lesson = catalog.load().get("101.04")
    sol = grader.grade(lesson, "solution")
    stub = grader.grade(lesson, "stub")
    assert sol.total > 0 and sol.all_passed, sol.output
    assert stub.total == sol.total and stub.none_passed, stub.output


def test_grader_partial_workspace(isolated_state: Path) -> None:
    lesson = catalog.load().get("101.04")
    dest, created = workspace.create(lesson)
    assert created
    text = dest.read_text(encoding="utf-8").replace(
        '    """Return each category once, sorted A→Z.',
        '    return sorted(set(categories))\n    """Return each category once, sorted A→Z.',
    )
    dest.write_text(text, encoding="utf-8")
    report = grader.grade(lesson, "workspace")
    per = {name: (p, t) for name, p, t, _ in report.by_exercise(lesson)}
    assert per["unique_categories"] == (2, 2)
    assert per["last_n_items"][0] == 0
    assert 0 < report.passed < report.total


def test_workspace_never_overwrites_without_force(isolated_state: Path) -> None:
    lesson = catalog.load().get("101.04")
    dest, _ = workspace.create(lesson)
    dest.write_text("# my work", encoding="utf-8")
    _, created = workspace.create(lesson)
    assert not created and dest.read_text(encoding="utf-8") == "# my work"
    _, created = workspace.create(lesson, force=True)
    assert created and "NotImplementedError" in dest.read_text(encoding="utf-8")
    backups = list((dest.parent / ".bak").glob("exercises.*.py"))
    assert backups and backups[0].read_text(encoding="utf-8") == "# my work"


def test_reset_backs_up(isolated_state: Path) -> None:
    lesson = catalog.load().get("101.04")
    dest, _ = workspace.create(lesson)
    dest.write_text("# attempt", encoding="utf-8")
    bak = workspace.reset(lesson)
    assert bak and bak.read_text(encoding="utf-8") == "# attempt"
    assert "NotImplementedError" in dest.read_text(encoding="utf-8")


def test_next_respects_order_and_prerequisites(mini_repo: Path) -> None:
    cat = catalog.load(mini_repo)
    prog = Progress()
    assert prog.next_lesson(cat).id == "101.01"
    prog.mark_complete("101.01")
    assert prog.next_lesson(cat).id == "101.02"
    prog.mark_complete("101.02")
    prog.mark_complete("101.03")
    assert prog.next_lesson(cat) is None


def test_progress_round_trip_and_check(mini_repo: Path) -> None:
    prog = Progress()
    assert prog.record_check("101.01", 3, 5) is False
    assert prog.record_check("101.01", 5, 5) is True
    assert prog.record_check("101.01", 5, 5) is False  # completes only once
    assert prog.next_hint("101.01") == 1 and prog.next_hint("101.01") == 2
    prog.save()
    again = Progress.load()
    assert (
        again.is_done("101.01")
        and again.of("101.01").checks == 3
        and again.of("101.01").hints_shown == 2
    )
    assert Progress.file().is_relative_to(mini_repo.parent / "state")


def test_grader_reports_missing_workspace(isolated_state: Path) -> None:
    lesson = catalog.load().get("101.04")
    shutil.rmtree(isolated_state / "workspace", ignore_errors=True)
    report = grader.grade(lesson, "workspace")
    assert report.passed == 0 and report.total > 0
    assert any("course start" in t.message for t in report.tests)
