"""V5/V6 — runner commands from a learner's point of view (delta R1/R5)."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest
from typer.testing import CliRunner

from pyclass import doctor
from pyclass.cli import app

runner = CliRunner()
REPO = Path(__file__).resolve().parents[1]
PILOT_SOLUTION = REPO / "courses" / "101-fundamentals" / "04_collections" / "solutions.py"


def run(*args: str, input: str | None = None):
    return runner.invoke(app, list(args), input=input, catch_exceptions=False)


def test_full_learner_flow(mini_repo: Path, tmp_path: Path) -> None:
    r = run("next")
    assert "101.01" in r.output
    r = run("start", "101.01", "--no-open")
    assert r.exit_code == 0 and "Created" in r.output
    ws = tmp_path / "workspace" / "101.01" / "exercises.py"
    assert ws.exists()

    r = run("check", "101.01")
    assert r.exit_code == 1 and "0/8 checks passed" in r.output

    r = run("hint", "101.01")
    assert "Hint 1/" in r.output
    r = run("hint", "101.01")
    assert "Hint 2/" in r.output

    shutil.copy(PILOT_SOLUTION, ws)
    r = run("check", "101.01")
    assert r.exit_code == 0 and "Lesson complete" in r.output

    r = run("next")
    assert "101.02" in r.output
    r = run("progress")
    assert "1/3" in r.output


def test_start_keeps_existing_work(mini_repo: Path, tmp_path: Path) -> None:
    run("start", "101.01", "--no-open")
    ws = tmp_path / "workspace" / "101.01" / "exercises.py"
    ws.write_text("# mine", encoding="utf-8")
    r = run("start", "101.01", "--no-open")
    assert "Keeping your existing" in r.output and ws.read_text(encoding="utf-8") == "# mine"


def test_reset_requires_confirmation(mini_repo: Path, tmp_path: Path) -> None:
    run("start", "101.01", "--no-open")
    ws = tmp_path / "workspace" / "101.01" / "exercises.py"
    ws.write_text("# mine", encoding="utf-8")
    r = runner.invoke(app, ["reset", "101.01"], input="n\n")
    assert r.exit_code == 1 and ws.read_text(encoding="utf-8") == "# mine"
    r = run("reset", "101.01", "--yes")
    assert r.exit_code == 0 and "NotImplementedError" in ws.read_text(encoding="utf-8")
    assert list((ws.parent / ".bak").iterdir())


def test_check_without_start(mini_repo: Path) -> None:
    r = run("check", "101.02")
    assert r.exit_code == 1 and "course start 101.02" in r.output


def test_unknown_lesson(mini_repo: Path) -> None:
    r = runner.invoke(app, ["start", "999.99", "--no-open"])
    assert r.exit_code == 2 and "No lesson" in r.output


def test_progress_export(mini_repo: Path, tmp_path: Path) -> None:
    out = tmp_path / "p.csv"
    r = run("progress", "--export", str(out))
    assert r.exit_code == 0 and out.read_text(encoding="utf-8").startswith("lesson_id,")


def test_missing_group_gives_install_command_not_traceback(
    mini_repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Scenario optional-group: a lesson needing an absent group explains how to install it."""
    lesson_toml = mini_repo / "courses" / "101-fundamentals" / "01_lesson1" / "lesson.toml"
    lesson_toml.write_text(
        lesson_toml.read_text(encoding="utf-8").replace(
            'groups = ["core"]', 'groups = ["core", "spark"]'
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(doctor, "has_module", lambda name: name not in {"pyspark", "delta"})
    r = run("start", "101.01", "--no-open")
    assert r.exit_code == 0
    assert "uv sync --inexact --group spark" in r.output
    r = run("verify", "101.01")
    assert "skipped" in r.output


def test_doctor_runs(mini_repo: Path) -> None:
    r = runner.invoke(app, ["doctor"])
    assert "group:core" in r.output and "service:java" in r.output
    assert r.exit_code in (0, 1)


def test_validate_and_list(mini_repo: Path) -> None:
    assert "catalog valid" in run("validate").output
    assert "101.03" in run("list").output
