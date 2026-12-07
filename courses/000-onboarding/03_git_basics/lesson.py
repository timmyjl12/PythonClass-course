import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import shutil
    import subprocess
    import tempfile
    from pathlib import Path

    import marimo as mo

    from pyclass import lesson as L

    return L, Path, mo, shutil, subprocess, tempfile


@app.cell
def _(L):
    L.header("000.03")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Why version control?

    Have you ever saved `report_final.xlsx`, `report_final_v2.xlsx`, and `report_FINAL_USE_THIS.xlsx`?
    **Git** solves that problem for code and text files.

    Git is a **version control system**: it records snapshots of your project over time so you can:

    - see exactly what changed, when, and why;
    - go back to any earlier working version if you break something;
    - work on a new idea on a separate **branch** without touching the main copy;
    - collaborate with teammates on **GitHub** without emailing files back and forth.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## The three areas of Git

    Every Git project has three places where your changes live:

    1. **Working tree** — the actual files on your disk that you edit in VS Code.
    2. **Staging area** (the *index*) — a waiting room where you pick which changes go into the next snapshot.
    3. **Commit history** (the *repository*) — the permanent timeline of saved snapshots (**commits**).

    The everyday loop is simple:

    ```text
    edit files  --->  git add <file>  --->  git commit -m "message"
    (working tree)     (staging area)        (commit history)
    ```
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Core commands cheat sheet

    | Command | What it does |
    |---|---|
    | `git status` | Show modified, staged, and untracked files |
    | `git add <file>` | Move a file's changes into the staging area |
    | `git commit -m "..."` | Save the staged changes as a new commit |
    | `git log --oneline` | Show the commit history |
    | `git diff` | Show unstaged line-by-line changes |
    | `git branch` | List or create branches |
    | `git switch <branch>` | Switch to another branch (`-c` creates it) |
    | `git merge <branch>` | Combine another branch into the current one |
    | `git pull` | Download and merge changes from GitHub |
    | `git push` | Upload your local commits to GitHub |
    """)
    return


@app.cell
def _(L, shutil):
    has_git = shutil.which("git") is not None
    if not has_git:
        L.skipped("git is not installed on PATH")
    return (has_git,)


@app.cell
def _(mo):
    mo.md(r"""
    ## Live demo: init, add, commit, status, log

    Let's run real `git` commands inside a temporary folder so we never touch this course repository.
    Notice how `git status --short` (or `--porcelain`) gives a compact two-letter status code for every file:
    `??` means untracked, `A ` means staged (added), and ` M` means modified in the working tree.
    """)
    return


@app.cell
def _(Path, has_git, subprocess, tempfile):
    def run_git(repo: Path, *args: str) -> str:
        res = subprocess.run(
            ["git", *args],
            cwd=repo,
            capture_output=True,
            text=True,
            check=False,
        )
        return (res.stdout + res.stderr).strip()

    if has_git:
        with tempfile.TemporaryDirectory() as _tmp:
            _repo = Path(_tmp)
            run_git(_repo, "init", "-b", "main")
            run_git(_repo, "config", "user.name", "Learner")
            run_git(_repo, "config", "user.email", "learner@harborgoods.example")

            (_repo / "notes.txt").write_text("Harbor Goods Q1 notes\n", encoding="utf-8")
            print("1) After creating notes.txt:")
            print(run_git(_repo, "status", "--porcelain"))

            run_git(_repo, "add", "notes.txt")
            print("\n2) After git add notes.txt:")
            print(run_git(_repo, "status", "--porcelain"))

            run_git(_repo, "commit", "-m", "Add Q1 notes")
            print("\n3) After git commit:")
            print(run_git(_repo, "log", "--oneline"))
    return (run_git,)


@app.cell
def _(mo):
    mo.md(r"""
    ## Viewing changes with `git diff`

    Before you stage or commit, `git diff` shows every line you added (`+`) or removed (`-`).
    Reading your own diff is one of the best habits in software engineering: it catches typos and
    accidental debug prints before they enter history.
    """)
    return


@app.cell
def _(Path, has_git, run_git, tempfile):
    if has_git:
        with tempfile.TemporaryDirectory() as _tmp:
            _repo = Path(_tmp)
            run_git(_repo, "init", "-b", "main")
            run_git(_repo, "config", "user.name", "Learner")
            run_git(_repo, "config", "user.email", "learner@harborgoods.example")
            _f = _repo / "prices.csv"
            _f.write_text("sku,price\nHG-001,19.99\n", encoding="utf-8")
            run_git(_repo, "add", "prices.csv")
            run_git(_repo, "commit", "-m", "Add initial prices")

            _f.write_text("sku,price\nHG-001,24.99\nHG-002,9.50\n", encoding="utf-8")
            print(run_git(_repo, "diff"))
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Branches and merging

    A **branch** is a lightweight movable pointer to a commit. Creating a branch lets you experiment
    safely while `main` stays clean. When your work is ready, you switch back to `main` and **merge**
    the branch in.
    """)
    return


@app.cell
def _(Path, has_git, run_git, tempfile):
    if has_git:
        with tempfile.TemporaryDirectory() as _tmp:
            _repo = Path(_tmp)
            run_git(_repo, "init", "-b", "main")
            run_git(_repo, "config", "user.name", "Learner")
            run_git(_repo, "config", "user.email", "learner@harborgoods.example")
            (_repo / "README.md").write_text("# Harbor Goods\n", encoding="utf-8")
            run_git(_repo, "add", "README.md")
            run_git(_repo, "commit", "-m", "Initial commit")

            run_git(_repo, "switch", "-c", "add-returns")
            (_repo / "returns.txt").write_text("30-day return policy\n", encoding="utf-8")
            run_git(_repo, "add", "returns.txt")
            run_git(_repo, "commit", "-m", "Add return policy")

            run_git(_repo, "switch", "main")
            run_git(_repo, "merge", "add-returns")
            print(run_git(_repo, "log", "--oneline"))
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Resolving a merge conflict

    A **merge conflict** happens when two branches edit the *same lines* of the *same file*.
    Git cannot guess which version you want, so it marks the file with conflict markers:

    ```text
    <<<<<<< HEAD
    your current branch's version
    =======
    the incoming branch's version
    >>>>>>> other-branch
    ```

    To resolve it:
    1. Open the file and keep (or combine) the lines you want.
    2. Delete the `<<<<<<<`, `=======`, and `>>>>>>>` marker lines.
    3. Run `git add <file>` and `git commit`.
    """)
    return


@app.cell
def _(Path, has_git, run_git, tempfile):
    if has_git:
        with tempfile.TemporaryDirectory() as _tmp:
            _repo = Path(_tmp)
            run_git(_repo, "init", "-b", "main")
            run_git(_repo, "config", "user.name", "Learner")
            run_git(_repo, "config", "user.email", "learner@harborgoods.example")
            _f = _repo / "shipping.txt"
            _f.write_text("free_shipping_min=50\n", encoding="utf-8")
            run_git(_repo, "add", "shipping.txt")
            run_git(_repo, "commit", "-m", "Set free shipping threshold")

            run_git(_repo, "switch", "-c", "holiday-promo")
            _f.write_text("free_shipping_min=35\n", encoding="utf-8")
            run_git(_repo, "commit", "-am", "Lower shipping threshold for holiday")

            run_git(_repo, "switch", "main")
            _f.write_text("free_shipping_min=60\n", encoding="utf-8")
            run_git(_repo, "commit", "-am", "Raise shipping threshold to 60")

            print("Merge output:")
            print(run_git(_repo, "merge", "holiday-promo"))
            print("\nFile contents with conflict markers:")
            print(_f.read_text(encoding="utf-8"))
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## `.gitignore`: keeping junk out of Git

    Some files should **never** be committed: virtual environments (`.venv/`), Python caches (`__pycache__/`),
    build outputs, and secret `.env` files. List their patterns in a file named `.gitignore` at the root
    of your repository.

    Common patterns:
    - `*.pyc` — ignore any file ending in `.pyc`
    - `.venv/` — ignore the entire `.venv` folder
    - `.env` — ignore a specific file with secrets
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Writing good commit messages

    Your future self will read `git log` six months from now. Make it helpful:

    - **Start with an imperative verb:** "Add return policy", not "Added return policy" or "changes".
    - **Keep the subject line under 72 characters** so it does not wrap in terminals or GitHub.
    - **No trailing period** on the subject line.
    - **Leave a blank line** before adding a longer body explaining *why*.
    """)
    return


@app.cell
def _(L):
    q = L.quiz(
        "You edited `exercises.py` and want to save a snapshot to your local Git history. Which order is right?",
        [
            "git commit, then git add",
            "git add exercises.py, then git commit -m '...'",
            "git push, then git commit",
        ],
        answer="git add exercises.py, then git commit -m '...'",
        why="`git add` stages the changes first, and `git commit` records the staged snapshot in history.",
    )
    q.ui
    return (q,)


@app.cell
def _(q):
    q.feedback()
    return


@app.cell
def _(L):
    L.mistakes(
        [
            (
                "Committing `.venv/`, data dumps, or `.env` secrets",
                "add them to `.gitignore` before `git add`",
            ),
            (
                "Writing vague commit messages like `fix` or `wip`",
                "use a short imperative summary like `Fix shipping fee for store orders`",
            ),
            (
                "Panicking at a merge conflict",
                "read the `<<<<<<<` / `>>>>>>>` markers, keep what you want, `git add`, and `git commit`",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("000.03")
    return


if __name__ == "__main__":
    app.run()
