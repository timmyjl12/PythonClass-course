"""Regression tests for the second-opinion review findings (evidence/second-opinion-2026-12-07-123152.md)."""

from __future__ import annotations

from pathlib import Path

import pytest
from typer.testing import CliRunner

from pyclass import catalog, grader, site
from pyclass.cli import app
from pyclass.data import build

runner = CliRunner()


# C1 — the site builder must never delete folders it does not own
def test_site_refuses_foreign_nonempty_folder(tmp_path: Path) -> None:
    precious = tmp_path / "docs"
    precious.mkdir()
    (precious / "notes.md").write_text("keep me", encoding="utf-8")
    with pytest.raises(ValueError, match="not created by"):
        site.build(out=precious, export_lessons=False, log=lambda _m: None)
    assert (precious / "notes.md").read_text(encoding="utf-8") == "keep me"


def test_site_rebuilds_its_own_folder(tmp_path: Path) -> None:
    out = tmp_path / "site"
    site.build(out=out, export_lessons=False, log=lambda _m: None)
    site.build(
        out=out, export_lessons=False, log=lambda _m: None
    )  # second build replaces the first
    assert (out / site.MARKER).exists() and (out / "index.html").exists()
    assert not out.with_name("site.building").exists()


def test_site_accepts_markerless_previous_build(tmp_path: Path) -> None:
    """Builds from before the marker existed (or half-deleted ones) are recognised by their layout."""
    out = tmp_path / "site"
    site.build(out=out, export_lessons=False, log=lambda _m: None)
    (out / site.MARKER).unlink()
    site.build(out=out, export_lessons=False, log=lambda _m: None)
    assert (out / site.MARKER).exists()


def test_site_swap_keeps_old_site_when_rename_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    out = tmp_path / "site"
    site.build(out=out, export_lessons=False, log=lambda _m: None)
    real_rename = Path.rename

    def flaky(self: Path, target: Path):  # simulate Windows: the old site is in use
        if self == out.resolve():
            raise PermissionError(13, "in use")
        return real_rename(self, target)

    monkeypatch.setattr(Path, "rename", flaky)
    with pytest.raises(OSError, match="Close any program"):
        site.build(out=out, export_lessons=False, log=lambda _m: None)
    assert (out / site.MARKER).exists() and (out / "index.html").exists()  # old site intact


def test_site_refuses_foreign_staging_folder(tmp_path: Path) -> None:
    staging = tmp_path / "site.building"
    staging.mkdir()
    (staging / "keep.txt").write_text("not ours", encoding="utf-8")
    with pytest.raises(ValueError):
        site.build(out=tmp_path / "site", export_lessons=False, log=lambda _m: None)
    assert (staging / "keep.txt").exists()


def test_site_refuses_repo_root() -> None:
    from pyclass.paths import repo_root

    with pytest.raises(ValueError):
        site.build(out=repo_root(), export_lessons=False, log=lambda _m: None)


# H2 — verify must not be green when it verified nothing
def test_verify_empty_selection_fails(mini_repo: Path) -> None:
    r = runner.invoke(app, ["verify", "--track", "999"])
    assert r.exit_code == 2 and "Unknown track" in r.output


def test_verify_accepts_comma_separated_tracks(mini_repo: Path) -> None:
    r = runner.invoke(app, ["verify", "--track", "101,101", "--skip-run"])
    assert r.exit_code == 0 and "3 lesson(s) verified" in r.output
    r = runner.invoke(app, ["verify", "--track", "101,000", "--skip-run"])
    assert r.exit_code == 2 and "000" in r.output  # the mini repo has no 000 track


def test_verify_strict_fails_on_skip(mini_repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from pyclass import doctor

    toml = mini_repo / "courses" / "101-fundamentals" / "01_lesson1" / "lesson.toml"
    toml.write_text(
        toml.read_text(encoding="utf-8").replace('groups = ["core"]', 'groups = ["core", "spark"]'),
        encoding="utf-8",
    )
    monkeypatch.setattr(doctor, "has_module", lambda name: name not in {"pyspark", "delta"})
    assert runner.invoke(app, ["verify", "101.01"]).exit_code == 0
    r = runner.invoke(app, ["verify", "101.01", "--strict"])
    assert r.exit_code == 1 and "skipped" in r.output


# H2 — skipped tests are not "failures", and every declared exercise must be tested
def test_skipped_tests_are_reported_separately(tmp_path: Path, mini_repo: Path) -> None:
    lesson = catalog.load(mini_repo).get("101.01")
    test_file = lesson.file("test_exercises.py")
    test_file.write_text(
        "import pytest\n\ndef test_last_n_items(ex):\n    pytest.skip('no java')\n",
        encoding="utf-8",
    )
    report = grader.grade(lesson, "stub")
    assert report.skipped == 1 and report.passed == 0
    assert "add_to_cart" in report.uncovered(lesson)


# MEDIUM — learner code that hangs produces feedback instead of a crash
def test_grader_timeout_reports_every_exercise(mini_repo: Path, tmp_path: Path) -> None:
    lesson = catalog.load(mini_repo).get("101.01")
    ws = tmp_path / "workspace" / "101.01"
    ws.mkdir(parents=True)
    ws.joinpath("exercises.py").write_text("while True:\n    pass\n", encoding="utf-8")
    report = grader.grade(lesson, "workspace", timeout=8)
    assert report.timed_out and report.passed == 0
    assert {t.status for t in report.tests} == {"error"}


# MEDIUM — learner syntax errors show up per exercise
def test_grader_collection_error_is_visible(mini_repo: Path, tmp_path: Path) -> None:
    lesson = catalog.load(mini_repo).get("101.01")
    ws = tmp_path / "workspace" / "101.01"
    ws.mkdir(parents=True)
    ws.joinpath("exercises.py").write_text("def broken(:\n", encoding="utf-8")
    report = grader.grade(lesson, "workspace")
    assert report.total >= len(lesson.exercises) and report.passed == 0


# Review 2 L5 — a broken *test file* (collection error) is reported per exercise with the reason
def test_collection_error_in_test_file_is_explained(mini_repo: Path) -> None:
    lesson = catalog.load(mini_repo).get("101.01")
    lesson.file("test_exercises.py").write_text(
        "import does_not_exist_anywhere\n", encoding="utf-8"
    )
    report = grader.grade(lesson, "solution")
    assert report.passed == 0 and report.total == len(lesson.exercises)
    assert all("does_not_exist_anywhere" in t.message for t in report.tests)


# MEDIUM — dataclasses in learner files need sys.modules registration
def test_dataclass_in_exercise_module_imports(mini_repo: Path, tmp_path: Path) -> None:
    lesson = catalog.load(mini_repo).get("101.01")
    ws = tmp_path / "workspace" / "101.01"
    ws.mkdir(parents=True)
    solution = lesson.file("solutions.py").read_text(encoding="utf-8")
    ws.joinpath("exercises.py").write_text(
        "from __future__ import annotations\nfrom dataclasses import dataclass\n\n"
        "@dataclass\nclass Item:\n    sku: str\n\n"
        + solution.replace("from __future__ import annotations", ""),
        encoding="utf-8",
    )
    report = grader.grade(lesson, "workspace")
    assert report.all_passed, report.output[-1500:]


# MEDIUM — headless runs never see real LLM credentials
def test_offline_env_strips_llm_credentials(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PYCLASS_LLM_API_KEY", "sk-secret")
    monkeypatch.setenv("PYCLASS_LLM_BASE_URL", "https://example.invalid")
    env = grader.offline_env(PYCLASS_TARGET="solution")
    assert "PYCLASS_LLM_API_KEY" not in env and "PYCLASS_LLM_BASE_URL" not in env
    assert env["PYCLASS_TARGET"] == "solution"


# MEDIUM — coverage notices a whole missing track and hard-coded data paths
def test_coverage_flags_missing_track_and_hardcoded_paths(mini_repo: Path) -> None:
    lesson_py = mini_repo / "courses" / "101-fundamentals" / "01_lesson1" / "lesson.py"
    lesson_py.write_text(
        lesson_py.read_text(encoding="utf-8") + '\nP = "data/small/clean/orders.csv"\n',
        encoding="utf-8",
    )
    problems = "\n".join(catalog.validate(catalog.load(mini_repo), coverage=True))
    assert "track 104: missing from curriculum.toml" in problems
    assert "ad-hoc" in problems


# H4 — custom seeds never share files with the default dataset; formats are only "present" once complete
def test_seed_folders_are_separate(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PYCLASS_DATA_DIR", str(tmp_path))
    assert build.size_dir("tiny") == tmp_path / "tiny"
    assert build.size_dir("tiny", 7) == tmp_path / "tiny-seed7"
    build.generate_size("tiny", seed=7)
    assert build.is_present("tiny", "clean", "csv", seed=7)
    assert not build.is_present("tiny", "clean", "csv")  # default seed was never generated here


def test_partial_write_is_not_present(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PYCLASS_DATA_DIR", str(tmp_path))
    folder = tmp_path / "tiny" / "clean"
    folder.mkdir(parents=True)
    (folder / "orders.csv").write_text(
        "order_id\n", encoding="utf-8"
    )  # looks present, but no marker
    assert not build.is_present("tiny", "clean", "csv")
