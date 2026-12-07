"""`course new <id> <slug>`: create a lesson skeleton that already passes `course validate` and `course verify`."""

from __future__ import annotations

from pathlib import Path

from .catalog import load, normalise_id

LESSON_PY = '''import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo

    from pyclass import data
    from pyclass import lesson as L

    return L, data, mo


@app.cell
def _(L):
    L.header("{id}")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## The idea

    Explain the concept in plain words first. Then show it on real (Harbor Goods) data.
    """)
    return


@app.cell
def _(data):
    orders = data.load("orders")
    orders.head()
    return (orders,)


@app.cell
def _(L):
    L.mistakes([("Doing X", "Do Y instead")])
    return


@app.cell
def _(L):
    L.next_steps("{id}")
    return


if __name__ == "__main__":
    app.run()
'''

EXERCISES_PY = '''"""{id} · {title} — exercises.

Edit this file in workspace/{id}/ (created by `uv run course start {id}`), then run
`uv run course check {id}`. Replace each `raise NotImplementedError` with your code.
"""


def example(x: int) -> int:
    """Return x doubled."""
    raise NotImplementedError
'''

SOLUTIONS_PY = '''"""{id} · {title} — reference solutions (no peeking until you have tried!)."""


def example(x: int) -> int:
    """Return x doubled."""
    return x * 2
'''

TEST_PY = '''"""Grader for {id}. Test names are `test_<exercise>` or `test_<exercise>__<detail>`."""


def test_example(ex):
    assert ex.example(2) == 4, "example(2) should return 4"
'''

LESSON_TOML = """id = "{id}"
title = "{title}"
minutes = 30
summary = "One sentence on what this lesson is about."
objectives = ["Objective one", "Objective two", "Objective three"]
prerequisites = []
groups = ["core"]
graded = true
export = "html"

[[exercises]]
name = "example"
hints = ["First hint: nudge.", "Second hint: nearly the answer."]
"""


def create(lesson_id: str, slug: str, title: str) -> Path:
    lid = normalise_id(lesson_id)
    track_id, num = lid.split(".")
    cat = load()
    track = cat.track(track_id)
    folder = track.dir / f"{num}_{slug}"
    if folder.exists():
        raise FileExistsError(folder)
    folder.mkdir(parents=True)
    fmt = {"id": lid, "title": title}
    files = {
        "lesson.py": LESSON_PY,
        "exercises.py": EXERCISES_PY,
        "solutions.py": SOLUTIONS_PY,
        "test_exercises.py": TEST_PY,
        "lesson.toml": LESSON_TOML,
    }
    for name, template in files.items():
        body = template.replace("{id}", fmt["id"]).replace("{title}", fmt["title"])
        (folder / name).write_text(body, encoding="utf-8", newline="\n")
    return folder
