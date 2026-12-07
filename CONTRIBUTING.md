# Contributing — how to write a lesson

Every lesson is a folder `courses/<track>/<NN_slug>/` with five files. The catalog (`curriculum.toml` + each
`lesson.toml`) is the **only** navigation. Nobody edits a table of contents by hand.

```
courses/101-fundamentals/04_collections/
  lesson.py          # marimo notebook: the teaching
  lesson.toml        # id, title, minutes, objectives, prerequisites, exercises + hints
  exercises.py       # stubs learners fill in (each body: raise NotImplementedError)
  solutions.py       # reference answers (CI proves every test passes)
  test_exercises.py  # grader (CI proves every test FAILS on the stub)
```

Reading-only lessons set `graded = false` and need only `lesson.py` + `lesson.toml`.

## Workflow

```bash
uv run course new 101.05 dictionaries --title "Dictionaries"   # scaffold that already passes verify
uv run marimo edit courses/101-fundamentals/05_dictionaries/lesson.py
uv run course verify 101.05      # lint + run + solution passes + stub fails
uv run course validate --coverage
```

The gold-standard example is **`courses/101-fundamentals/04_collections/`**. Copy its shape.

## `lesson.toml`

```toml
id = "101.05"                       # TTT.NN, NN matches the folder prefix
title = "Dictionaries"
minutes = 45
summary = "One plain-English sentence."
objectives = ["at least", "three", "observable skills"]   # start with a verb
prerequisites = ["101.04"]          # must be earlier lessons
groups = ["core"]                   # core | data | web | spark | ai
graded = true
export = "html"                     # html (static, default) | wasm (only if every import works in Pyodide)
max_seconds = 120                   # headless run budget for CI
requires = []                       # optional external services the lesson can SKIP: java, docker, postgres, llm
legacy = ["101/Dictionaries.ipynb"] # old notebooks this lesson replaces (migration map)

[[exercises]]
name = "count_by_channel"           # matches a function in exercises.py
hints = ["nudge", "stronger nudge"] # at least 2, ordered gentle → nearly-the-answer
```

## `lesson.py` (marimo) rules

1. **First cell** imports `marimo as mo`, `from pyclass import data`, `from pyclass import lesson as L`.
2. **Second cell** is `L.header("<id>")`. It renders the title, time, objectives and practice commands from the TOML.
3. **Teach in small steps.** Each step is a markdown cell (`mo.md(r"""...""")`) followed by a short code cell. Prefer
   `print(...)` or a final bare expression so the output shows up in exports.
4. **Use the Harbor Goods data** (`data.load("orders")` etc.) for anything data-shaped. Never use file paths
   into `helpers/` or absolute paths. Use toy literals only when the concept is clearer without data.
5. **At least one interactive element** (`mo.ui.slider`, `dropdown`, `text`, …) or a quiz (`L.quiz(...)` with
   `q.ui` in one cell and `q.feedback()` in the next).
6. **End with** `L.mistakes([...])` (common mistakes → the fix) and then `L.next_steps("<id>")`.
7. **marimo constraints:**
   - A global name may be defined in only one cell. Use `_name` for throwaway variables in a cell.
   - Cells return the names that later cells use.
   - Do not mutate an object created in another cell. Copy it first.
   - Expected errors are shown with `try/except` and a printed message, never by letting a cell crash.
8. **Optional services:** check with `reason = L.requires("java")`. If `reason` is set, display `L.skipped(reason)` and
   skip that part. The lesson must still exit 0 (`course verify`).
9. **Fast:** the whole lesson runs in well under `max_seconds` on a laptop. Use `size="tiny"` unless the point
   is scale. Note: `small`/`medium` are generated on first use and that takes time.
10. **Tone:** plain English, short sentences, second person. Define every term the first time it appears. Assume a
    smart colleague who has never programmed (101) or who knows the previous lessons (later tracks).

## Exercises and graders

- `exercises.py`: typed function signatures + a docstring with the spec and at least one `>>>` example. The body is exactly
  `raise NotImplementedError`. No other code runs at import time.
- `solutions.py`: same signatures, idiomatic and commented where a learner might wonder "why".
- `test_exercises.py`: tests take the `ex` fixture (the module under test) and are named `test_<exercise>` or
  `test_<exercise>__<what>`. Every assert has a learner-friendly message where the failure would be confusing.
  Include at least one edge case per exercise, and use the tiny dataset where it makes sense.
- **Every test must fail on the stub.** A test that passes against `raise NotImplementedError` is not testing anything.
- Exercises must be deterministic and offline (no network, no clock, no randomness without a seed).

## Before you open a PR

```bash
uv run ruff check src tests courses && uv run ruff format src tests courses
uv run course validate --coverage
uv run course verify <your lesson ids>
uv run pytest -m "not slow"
```
