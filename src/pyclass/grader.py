"""Run a lesson's pytest grader against a target and summarise the result per exercise (R4)."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path

from .catalog import Lesson
from .paths import repo_root

# Headless grading must never call a paid provider, whatever is set in the learner's shell (D7).
_FORCE_OFFLINE = ("PYCLASS_LLM_BASE_URL", "PYCLASS_LLM_API_KEY", "PYCLASS_LLM_MODEL")


# Third-party notices learners cannot act on (see pyclass/__init__.py). Set through the environment so they are
# silenced in every subprocess the course starts, whatever a lesson happens to import first.
_QUIET_WARNINGS = ",".join(
    [
        "ignore:PySpark does not yet fully support pandas:FutureWarning",
        "ignore:Using `httpx` with `starlette.testclient` is deprecated",
    ]
)


def offline_env(**extra: str) -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if k not in _FORCE_OFFLINE}
    quiet = ",".join(filter(None, [env.get("PYTHONWARNINGS", ""), _QUIET_WARNINGS]))
    env.update(
        PYTHONIOENCODING="utf-8", PYTHONWARNINGS=quiet, MLFLOW_DISABLE_AGENT_HINT="1", **extra
    )
    return env


@dataclass
class TestResult:
    name: str
    status: str  # passed | failed | error | skipped
    message: str = ""

    @property
    def passed(self) -> bool:
        return self.status == "passed"


@dataclass
class GradeReport:
    lesson_id: str
    target: str
    tests: list[TestResult] = field(default_factory=list)
    returncode: int = 0
    output: str = ""
    timed_out: bool = False

    @property
    def passed(self) -> int:
        return sum(t.passed for t in self.tests)

    @property
    def skipped(self) -> int:
        return sum(t.status == "skipped" for t in self.tests)

    @property
    def total(self) -> int:
        return len(self.tests)

    @property
    def all_passed(self) -> bool:
        return self.total > 0 and self.passed == self.total

    @property
    def none_passed(self) -> bool:
        return self.total > 0 and self.passed == 0

    def by_exercise(self, lesson: Lesson) -> list[tuple[str, int, int, str]]:
        """(exercise, passed, total, first failure message) per declared exercise, in declared order."""
        out = []
        for exercise in lesson.exercises:
            mine = [t for t in self.tests if _belongs(t.name, exercise.name)]
            fail = next((t.message for t in mine if not t.passed), "")
            out.append((exercise.name, sum(t.passed for t in mine), len(mine), fail))
        return out

    def uncovered(self, lesson: Lesson) -> list[str]:
        """Declared exercises that no test checks (a grading hole)."""
        return [name for name, _p, total, _m in self.by_exercise(lesson) if total == 0]


def _belongs(test_name: str, exercise: str) -> bool:
    base = test_name.split("[", 1)[0]
    return base == f"test_{exercise}" or base.startswith(f"test_{exercise}__")


def grade(lesson: Lesson, target: str = "workspace", timeout: int = 300) -> GradeReport:
    test_file = lesson.file("test_exercises.py")
    report = GradeReport(lesson.id, target)
    with tempfile.TemporaryDirectory() as tmp:
        junit = Path(tmp) / "junit.xml"
        cmd = [
            sys.executable, "-m", "pytest", str(test_file), "-q", "--no-header",
            "-p", "no:cacheprovider", f"--junitxml={junit}", f"--rootdir={repo_root()}",
            "-o", "testpaths=", "--import-mode=importlib",
        ]  # fmt: skip
        try:
            proc = subprocess.run(
                cmd, capture_output=True, text=True, env=offline_env(PYCLASS_TARGET=target),
                cwd=repo_root(), timeout=timeout, encoding="utf-8", errors="replace",
            )  # fmt: skip
        except subprocess.TimeoutExpired:
            # An infinite loop in learner code must produce feedback, not a crash.
            report.timed_out = True
            report.returncode = -1
            report.output = (
                f"The checks did not finish within {timeout}s. Look for an endless loop."
            )
            report.tests = [
                TestResult(f"test_{ex.name}", "error", f"timed out after {timeout}s")
                for ex in lesson.exercises
            ]
            return report
        report.returncode = proc.returncode
        report.output = proc.stdout + proc.stderr
        if junit.exists():
            for case in ET.parse(junit).getroot().iter("testcase"):
                status, message = "passed", ""
                for tag in ("failure", "error", "skipped"):
                    node = case.find(tag)
                    if node is not None:
                        status = {"failure": "failed"}.get(tag, tag)
                        first = (node.get("message") or "").strip().splitlines()
                        message = first[0] if first else tag
                        break
                report.tests.append(TestResult(case.get("name", "?"), status, message))
        belongs = any(_belongs(t.name, ex.name) for t in report.tests for ex in lesson.exercises)
        if lesson.exercises and not belongs:
            # The test file itself could not be collected (pytest reports a single "collection failure" case or
            # nothing). Show every exercise as failed with the real reason instead of "0/0 not attempted".
            errors = [
                ln.strip()[2:].strip()
                for ln in report.output.splitlines()
                if ln.strip().startswith("E ")
            ]
            tail = report.output.strip().splitlines() or ["the checks could not start"]
            reason = errors[-1] if errors else tail[-1]
            report.tests = [
                TestResult(f"test_{ex.name}", "error", f"could not run the checks: {reason}")
                for ex in lesson.exercises
            ]
    return report
