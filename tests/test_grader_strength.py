"""Grader strength (review lesson learned): graders must reject plausible WRONG answers, not just the stub.

Each mutant takes the reference solution, applies a small realistic mistake, and asserts the grader catches it.
A mutant that no longer applies (the solution text changed) fails loudly, so the test is updated, never silently weakened.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from pyclass import catalog, grader

# (lesson id, description, regex on solutions.py, replacement)
MUTANTS = [
    ("101.04", "slice off-by-one", r"return items\[-n:\]", "return items[-n + 1 :]"),
    ("101.04", "mutates the input cart", r"new_cart = cart\.copy\(\)", "new_cart = cart"),
    ("101.06", "VIP threshold off by one", r"amt >= 100", "amt > 100"),
    (
        "101.19",
        "pivot includes cancelled orders",
        r'completed = orders\[orders\["status"\] == "completed"\]\[\["order_id", "store_id"\]\]',
        'completed = orders[["order_id", "store_id"]]',
    ),
    ("103.03", "sample instead of population std", r"F\.stddev_pop\(", "F.stddev_samp("),
    (
        "102.09",
        "MAE measured on the training set",
        r"mae = float\(mean_absolute_error\(y_test, preds\)\)",
        "mae = float(mean_absolute_error(y_train, model.predict(X_train)))",
    ),
    (
        "102.11",
        "returns the failed response instead of raising",
        r"\n    last_resp\.raise_for_status\(\)",
        "",
    ),
    (
        "102.12",
        "first_completed awaits in order instead of racing",
        r"done, pending = await asyncio\.wait\(tasks, return_when=asyncio\.FIRST_COMPLETED\)",
        "done, pending = {tasks[0]}, set(tasks[1:]); await tasks[0]",
    ),
    (
        "102.03",
        "counts cancelled orders",
        r"done = orders\[orders\[\"status\"\] == \"completed\"\]",
        "done = orders",
    ),
    (
        "104.11",
        "ignores the model and returns a canned summary",
        r"summary=result\.content",
        'summary="Sales look healthy this month."',
    ),
    (
        "102.18",
        "ignores the end of the date window",
        r"\s*& \(avt\[\"month\"\] <= pd\.Timestamp\(end\)\)",
        "",
    ),
]


@pytest.mark.parametrize(
    ("lesson_id", "what", "pattern", "repl"), MUTANTS, ids=[f"{m[0]}-{m[1]}" for m in MUTANTS]
)
def test_grader_catches_mutant(
    lesson_id: str,
    what: str,
    pattern: str,
    repl: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    lesson = catalog.load().get(lesson_id)
    source = lesson.file("solutions.py").read_text(encoding="utf-8")
    mutated, n = re.subn(pattern, repl, source, count=1)
    assert n == 1, f"mutant '{what}' no longer applies to {lesson_id}/solutions.py. Update MUTANTS"
    ws = tmp_path / lesson_id
    ws.mkdir()
    (ws / "exercises.py").write_text(mutated, encoding="utf-8")
    monkeypatch.setenv("PYCLASS_WORKSPACE", str(tmp_path))
    from pyclass import doctor

    if doctor.lesson_blockers(lesson):
        pytest.skip(
            f"{lesson_id} cannot run here (e.g. Spark on Windows); checked in the Linux CI job"
        )
    report = grader.grade(lesson, "workspace")
    assert report.total > 0
    failed = sum(t.status in {"failed", "error"} for t in report.tests)
    assert failed > 0, (
        f"{lesson_id} grader accepted a wrong answer: {what} ({report.skipped} skipped)"
    )
