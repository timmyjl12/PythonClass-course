# How to use this course

## One-time setup (about 10 minutes)

1. **Install uv.** It installs Python and every package for you.
   - Windows (PowerShell): `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`
   - macOS / Linux: `curl -LsSf https://astral.sh/uv/install.sh | sh`
2. **Get the course:** `git clone <repository-url>` then `cd PythonClass`
3. **Install everything:** `uv sync`
4. **Check:** `uv run course doctor`. Every core row should show ✔.

Optional extras:
- `uv sync --inexact --group spark` adds Spark for track 103. It also needs Java 17, or use `uv run course docker …`.
- `uv sync --inexact --group ai` adds MLflow for lesson 104.10.

## The learning loop

| Step | Command |
|---|---|
| What's next? | `uv run course next` |
| Open the lesson and set up exercises | `uv run course start 101.04` |
| Edit your answers | `workspace/101.04/exercises.py` |
| Check your answers | `uv run course check 101.04` |
| Stuck? Get one hint at a time | `uv run course hint 101.04` |
| Mark a reading lesson done | `uv run course done 000.01` |
| See your progress | `uv run course progress` |
| Start over on a lesson (your file is backed up) | `uv run course reset 101.04` |
| Prefer menus? | `uv run course` |

Your work lives in `workspace/` and your progress in `.course/`. Both are private to your computer and never
committed, so `git pull` to get course updates is always safe.

## Three ways to read a lesson

- **marimo** (default): `course start` opens the lesson as a live notebook. Change code and everything that depends on it
  updates automatically.
- **Jupyter**: add `--jupyter`, e.g. `uv run course start 101.04 --jupyter`.
- **Browser**: this website. Pages show each lesson with its output, so you can read before you run.

## marimo in 60 seconds

- Run a cell: **Ctrl/Cmd + Enter**. Run everything: the ▶ button.
- A variable can be **defined in only one cell**. Prefix throwaway names with `_` (e.g. `_tmp`) to keep them private to
  a cell.
- The order of cells on the page doesn't matter. marimo runs them in the order their data flows.
- Sliders, dropdowns and quizzes are live. Play with them.

## Spark (track 103) on Windows

Spark can *read* data on Windows but cannot *write* files without extra Hadoop tools. Pick one:

1. **WSL2 (recommended):** open Ubuntu, clone the course there, then `uv sync --inexact --group spark`.
2. **Docker:** `uv run course docker start 103.01` runs the course in a ready-made Linux container with Java.
3. **Databricks Free Edition:** import the lesson notebooks into a free workspace.

## Getting help

1. Read the error from the **bottom** up (lesson 000.04 shows how).
2. `uv run course hint <lesson>`.
3. `uv run course doctor` for setup problems.
4. Ask a colleague, and share the exact command and the full error.
