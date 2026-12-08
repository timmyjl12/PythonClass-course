"""Helpers used inside marimo lessons. They keep every lesson short and consistent.

import marimo as mo
from pyclass import lesson as L
L.header("101.04")            # title, time, objectives, from lesson.toml
L.callout("Tip", "...")       # coloured boxes
L.quiz("Which is mutable?", ["tuple", "list"], answer="list", why="Lists can change in place.")
L.requires("java")            # returns a skip message (instead of crashing) when a service is missing
"""

from __future__ import annotations

import os
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import marimo as mo

from .catalog import load, normalise_id

_KIND = {
    "tip": "success",
    "note": "info",
    "info": "info",
    "warning": "warn",
    "warn": "warn",
    "danger": "danger",
    "mistake": "danger",
    "try it": "neutral",
}


def header(lesson_id: str) -> Any:
    lesson = load().get(normalise_id(lesson_id))
    objectives = "\n".join(f"- {o}" for o in lesson.objectives)
    pre = ", ".join(lesson.prerequisites) or "none"
    graded = (
        (
            f"\n\n**Practice:** {len(lesson.exercises)} exercise(s). Run `uv run course start {lesson.id}`, "
            f"then `uv run course check {lesson.id}`."
        )
        if lesson.graded
        else ""
    )
    return mo.md(
        f"# {lesson.id} · {lesson.title}\n\n"
        f"*About {lesson.minutes} minutes · prerequisites: {pre}*\n\n"
        f"{lesson.summary}\n\n**You will be able to:**\n\n{objectives}{graded}"
    )


def callout(title: str, body: str, kind: str | None = None) -> Any:
    return mo.callout(
        mo.md(f"**{title}**\n\n{body}"), kind=_KIND.get((kind or title).lower(), "info")
    )


def mistakes(items: Sequence[tuple[str, str]]) -> Any:
    """A 'Common mistakes' box: (what people do wrong, what to do instead)."""
    rows = "\n".join(f"- **{bad}** → {fix}" for bad, fix in items)
    return mo.callout(mo.md(f"**Common mistakes**\n\n{rows}"), kind="warn")


@dataclass(frozen=True)
class Quiz:
    """A self-check question. Display ``q.ui`` in one cell and ``q.feedback()`` in the next."""

    ui: Any
    answer: str
    why: str

    def feedback(self) -> Any:
        return quiz_feedback(self)


def quiz(question: str, options: Sequence[str], answer: str, why: str) -> Quiz:
    if answer not in options:
        raise ValueError(f"quiz answer {answer!r} is not one of the options")
    return Quiz(
        mo.ui.radio(options=list(options), label=f"**Check yourself:** {question}"), answer, why
    )


def quiz_feedback(q: Quiz) -> Any:
    answer, why = q.answer, q.why
    value = q.ui.value
    if value is None:
        return mo.md("*Pick an answer above.*")
    if value == answer:
        return mo.callout(mo.md(f"✅ **Correct.** {why}"), kind="success")
    return mo.callout(
        mo.md(f"❌ **Not quite.** Try again. *Hint:* {why.split('.')[0]}."), kind="danger"
    )


def requires(*services: str) -> str | None:
    """Return a human-readable skip reason if any service is unavailable, else None."""
    from .doctor import service_available

    missing = [(s, d) for s in services for ok, d in [service_available(s)] if not ok]
    if not missing:
        return None
    return "; ".join(f"{s}: {d}" for s, d in missing)


def skipped(reason: str) -> Any:
    return mo.callout(
        mo.md(
            f"⏭️ **Skipped:** {reason}\n\nThe rest of the lesson still works. "
            "Run `uv run course doctor` to see how to enable this part."
        ),
        kind="neutral",
    )


def short_paths(text: str) -> str:
    """Replace this computer's course and temp folders with short placeholders (`data/...`, `<tmp>/...`).

    Query plans and tracebacks print absolute paths. Shortening them keeps output readable and avoids
    publishing the build machine's folder layout on the course website.
    """
    import re
    import tempfile

    from .paths import data_root, repo_root

    replacements = [
        (data_root(), "data"),
        (repo_root(), "."),
        (Path(tempfile.gettempdir()), "<tmp>"),
    ]
    for base, label in replacements:
        for form in {str(base.resolve()), base.resolve().as_posix()}:
            text = re.sub(r"(?:file:)?" + re.escape(form), label, text)
    return text


def traceback_text() -> str:
    """The current exception's traceback (like ``traceback.format_exc()``), made readable for a lesson.

    marimo runs each cell from a temporary file such as ``/tmp/marimo_42/__marimo__cell_Hstk_.py``. This shows
    it as ``lesson.py (cell Hstk)`` and shortens other local paths.
    """
    import re
    import traceback

    text = traceback.format_exc()
    text = re.sub(r'"[^"]*__marimo__cell_(\w+?)_\.py"', r'"lesson.py (cell \1)"', text)
    return short_paths(text)


def explain(df: Any, mode: str | None = None) -> None:
    """Print a Spark or Polars query plan with short paths (same information as ``df.explain()``)."""
    import contextlib
    import io

    if hasattr(df, "sparkSession"):  # Spark prints the plan; capture it
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            df.explain(mode) if mode else df.explain()
        plan = buf.getvalue()
    else:  # Polars LazyFrame returns the plan as a string
        plan = df.explain()
    print(short_paths(plan))


def is_ci() -> bool:
    return bool(os.environ.get("CI") or os.environ.get("PYCLASS_HEADLESS"))


def next_steps(lesson_id: str) -> Any:
    lid = normalise_id(lesson_id)
    cat = load()
    lessons = cat.lessons
    idx = next(i for i, x in enumerate(lessons) if x.id == lid)
    nxt = lessons[idx + 1] if idx + 1 < len(lessons) else None
    practice = (
        f"1. Practise: `uv run course start {lid}` then edit `workspace/{lid}/exercises.py`\n"
        f"2. Check: `uv run course check {lid}` (stuck? `uv run course hint {lid}`)\n"
    )
    if not lessons[idx].graded:
        practice = f"1. Mark this lesson done: `uv run course done {lid}`\n"
    after = (
        f"3. Continue: **{nxt.id} · {nxt.title}** (`uv run course next`)"
        if nxt
        else "3. 🎉 You finished the course!"
    )
    return mo.md(f"## Next steps\n\n{practice}{after}")
