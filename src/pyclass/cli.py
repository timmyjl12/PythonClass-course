"""`course`: the guided course runner.

uv run course              # interactive menu
uv run course next         # what should I do now?
uv run course start 101.04 # copy the exercises to workspace/ and open the lesson
uv run course check 101.04 # grade your work
uv run course hint 101.04  # reveal the next hint
"""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table

from . import catalog as catalog_mod
from . import doctor as doctor_mod
from . import export, grader, workspace
from .catalog import Catalog, Lesson
from .progress import Progress

app = typer.Typer(
    help="Guided Python course runner. Start with `course next`.",
    no_args_is_help=False,
    add_completion=False,
    rich_markup_mode="rich",
)
data_app = typer.Typer(help="Generate or inspect the Harbor Goods retail dataset.")
build_app = typer.Typer(help="Build the website or Jupyter notebooks from lesson sources.")
app.add_typer(data_app, name="data")
app.add_typer(build_app, name="build")

if os.name == "nt":  # make sure ✔/✘ etc. render on legacy Windows consoles
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
console = Console(highlight=False)

LessonArg = Annotated[str, typer.Argument(help="Lesson id, e.g. 101.04")]


def _cat() -> Catalog:
    try:
        return catalog_mod.load()
    except catalog_mod.CatalogError as exc:
        console.print(f"[red]Course catalog error:[/red] {exc}")
        raise typer.Exit(2) from exc


def _lesson(lesson_id: str) -> Lesson:
    try:
        return _cat().get(lesson_id)
    except KeyError as exc:
        console.print(f"[red]{exc.args[0]}[/red]")
        raise typer.Exit(2) from exc


def _blocked(lesson: Lesson) -> bool:
    blockers = doctor_mod.lesson_blockers(lesson)
    for b in blockers:
        kind, name = b.name.split(":")
        console.print(
            f"[yellow]This lesson needs the [bold]{name}[/bold] {kind} ({b.detail}).[/yellow]"
        )
        how = "Install it with" if kind == "group" else "Run it here instead"
        console.print(f"  {how}: [bold]{b.fix}[/bold]")
    return bool(blockers)


# --------------------------------------------------------------------------- navigation


@app.callback(invoke_without_command=True)
def main(ctx: typer.Context) -> None:
    """Show the interactive menu when no command is given."""
    if ctx.invoked_subcommand is None:
        menu()


def menu() -> None:
    cat, prog = _cat(), Progress.load()
    nxt = prog.next_lesson(cat)
    done = sum(prog.is_done(x.id) for x in cat.lessons)
    console.print(
        Panel.fit(
            f"[bold]{cat.title}[/bold]\n{done}/{len(cat.lessons)} lessons complete",
            border_style="cyan",
        )
    )
    choices = {
        "1": ("Continue with " + (f"{nxt.id} · {nxt.title}" if nxt else "(all done!)"), "next"),
        "2": ("Browse lessons", "list"),
        "3": ("My progress", "progress"),
        "4": ("Check my environment", "doctor"),
        "q": ("Quit", "quit"),
    }
    for key, (label, _) in choices.items():
        console.print(f"  [bold cyan]{key}[/bold cyan]  {label}")
    pick = Prompt.ask("Choose", choices=list(choices), default="1")
    action = choices[pick][1]
    if action == "next" and nxt:
        start(nxt.id)
    elif action == "list":
        list_lessons()
        chosen = Prompt.ask("Lesson id to start (blank to exit)", default="")
        if chosen:
            start(chosen)
    elif action == "progress":
        progress()
    elif action == "doctor":
        doctor()


@app.command("list")
def list_lessons(
    track: Annotated[str | None, typer.Option(help="Only this track, e.g. 101")] = None,
) -> None:
    """List every lesson with its status."""
    cat, prog = _cat(), Progress.load()
    for t in cat.tracks:
        if track and t.id != track:
            continue
        table = Table(title=f"{t.id} · {t.title}", title_justify="left", show_lines=False)
        table.add_column("", width=2)
        table.add_column("Lesson")
        table.add_column("Title")
        table.add_column("Min", justify="right")
        table.add_column("Needs")
        for x in t.lessons:
            mark = "✔" if prog.is_done(x.id) else ("…" if prog.of(x.id).started else " ")
            needs = ", ".join(g for g in x.groups if g != "core") + (
                " " + ",".join(x.requires) if x.requires else ""
            )
            table.add_row(mark, x.id, x.title, str(x.minutes), needs.strip())
        console.print(table)


@app.command()
def next() -> None:
    """Show the next lesson to do (first incomplete lesson whose prerequisites are done)."""
    lesson = Progress.load().next_lesson(_cat())
    if lesson is None:
        console.print("[green]🎉 Every lesson is complete![/green]")
        return
    console.print(
        Panel(
            f"[bold]{lesson.id} · {lesson.title}[/bold]  (~{lesson.minutes} min)\n{lesson.summary}\n\n"
            f"Start it with: [bold cyan]uv run course start {lesson.id}[/bold cyan]",
            title="Up next",
            border_style="cyan",
        )
    )


@app.command()
def start(
    lesson_id: LessonArg,
    jupyter: Annotated[
        bool, typer.Option("--jupyter", help="Open as a Jupyter notebook instead of marimo")
    ] = False,
    no_open: Annotated[bool, typer.Option("--no-open", help="Set up the workspace only")] = False,
    force: Annotated[
        bool, typer.Option("--force", help="Overwrite your workspace copy (a backup is kept)")
    ] = False,
) -> None:
    """Set up your exercise file and open the lesson."""
    lesson = _lesson(lesson_id)
    if _blocked(lesson):
        raise typer.Exit(0)
    prog = Progress.load()
    prog.mark_started(lesson.id)
    prog.save()
    if lesson.graded:
        path, created = workspace.create(lesson, force=force)
        rel = path.relative_to(Path.cwd()) if path.is_relative_to(Path.cwd()) else path
        console.print(("Created " if created else "Keeping your existing ") + f"[bold]{rel}[/bold]")
    console.print(
        f"[bold]{lesson.id} · {lesson.title}[/bold]: read the lesson, then edit your exercise file and run "
        f"[cyan]uv run course check {lesson.id}[/cyan]"
        if lesson.graded
        else f"[bold]{lesson.id} · {lesson.title}[/bold]: when finished, run [cyan]uv run course done {lesson.id}[/cyan]"
    )
    if no_open:
        return
    rc = export.open_jupyter(lesson) if jupyter else export.open_marimo(lesson)
    raise typer.Exit(rc)


@app.command("open")
def open_cmd(
    lesson_id: LessonArg, jupyter: Annotated[bool, typer.Option("--jupyter")] = False
) -> None:
    """Open a lesson without touching your workspace."""
    lesson = _lesson(lesson_id)
    raise typer.Exit(export.open_jupyter(lesson) if jupyter else export.open_marimo(lesson))


@app.command()
def check(lesson_id: LessonArg) -> None:
    """Grade the exercises in workspace/<lesson>/exercises.py."""
    lesson = _lesson(lesson_id)
    if not lesson.graded:
        console.print(
            f"{lesson.id} has no exercises. Mark it done with [cyan]uv run course done {lesson.id}[/cyan]."
        )
        return
    if not workspace.exercises_file(lesson).exists():
        console.print(
            f"[yellow]No workspace yet. Run [bold]uv run course start {lesson.id}[/bold] first.[/yellow]"
        )
        raise typer.Exit(1)
    if _blocked(lesson):
        raise typer.Exit(1)
    report = grader.grade(lesson, "workspace")
    table = Table(title=f"{lesson.id} · {lesson.title}", title_justify="left")
    table.add_column("Exercise")
    table.add_column("Result")
    table.add_column("Details", overflow="fold")
    for name, passed, total, msg in report.by_exercise(lesson):
        ok = total > 0 and passed == total
        table.add_row(
            name,
            f"[green]✔ {passed}/{total}[/green]" if ok else f"[red]✘ {passed}/{total}[/red]",
            "" if ok else (msg or "not attempted yet")[:300],
        )
    console.print(table)
    if report.total == 0:
        console.print("[red]The grader could not run. Output:[/red]")
        console.print(report.output[-3000:])
        raise typer.Exit(1)
    prog = Progress.load()
    newly = prog.record_check(lesson.id, report.passed, report.total)
    prog.save()
    if report.all_passed:
        console.print(
            f"[bold green]All {report.total} checks passed.[/bold green]"
            + (" Lesson complete! 🎉 Try [cyan]uv run course next[/cyan]." if newly else "")
        )
    else:
        console.print(
            f"{report.passed}/{report.total} checks passed. Stuck? [cyan]uv run course hint {lesson.id}[/cyan]"
        )
        raise typer.Exit(1)


@app.command()
def hint(
    lesson_id: LessonArg,
    number: Annotated[int | None, typer.Argument(help="Show a specific hint number")] = None,
) -> None:
    """Reveal hints one at a time (they are revealed in order)."""
    lesson = _lesson(lesson_id)
    hints = lesson.hints()
    if not hints:
        console.print("This lesson has no hints.")
        return
    prog = Progress.load()
    n = number if number is not None else prog.next_hint(lesson.id)
    prog.save()
    n = max(1, min(n, len(hints)))
    exercise, text = hints[n - 1]
    console.print(Panel(text, title=f"Hint {n}/{len(hints)} · {exercise}", border_style="yellow"))
    if n == len(hints):
        console.print(
            "[dim]That was the last hint. The reference answer is in solutions.py next to the lesson.[/dim]"
        )


@app.command()
def done(lesson_id: LessonArg) -> None:
    """Mark a reading-only lesson as complete."""
    lesson = _lesson(lesson_id)
    if lesson.graded:
        console.print(
            f"{lesson.id} is graded. Pass [cyan]uv run course check {lesson.id}[/cyan] to complete it."
        )
        raise typer.Exit(1)
    prog = Progress.load()
    prog.mark_complete(lesson.id)
    prog.save()
    console.print(f"[green]✔ {lesson.id} marked complete.[/green]")


@app.command()
def progress(
    export_csv: Annotated[
        Path | None, typer.Option("--export", help="Write progress to a CSV file")
    ] = None,
) -> None:
    """Show your progress per track."""
    cat, prog = _cat(), Progress.load()
    table = Table(title="Your progress", title_justify="left")
    for col in ("Track", "Done", "Bar"):
        table.add_column(col)
    for t in cat.tracks:
        total = len(t.lessons)
        d = sum(prog.is_done(x.id) for x in t.lessons)
        width = 20
        filled = round(width * d / total) if total else 0
        table.add_row(f"{t.id} · {t.title}", f"{d}/{total}", "█" * filled + "░" * (width - filled))
    console.print(table)
    if export_csv:
        import csv

        with export_csv.open("w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(
                [
                    "lesson_id",
                    "title",
                    "started",
                    "completed",
                    "checks",
                    "last_score",
                    "hints_shown",
                ]
            )
            for x in cat.lessons:
                p = prog.lessons.get(x.id)
                w.writerow(
                    [
                        x.id,
                        x.title,
                        p and p.started,
                        p and p.completed,
                        p and p.checks,
                        p and p.last_score,
                        p and p.hints_shown,
                    ]
                )
        console.print(f"Wrote {export_csv}")


@app.command()
def reset(lesson_id: LessonArg, yes: Annotated[bool, typer.Option("--yes", "-y")] = False) -> None:
    """Restore the original exercise file (your current file is backed up first)."""
    lesson = _lesson(lesson_id)
    if not yes and not typer.confirm(f"Reset workspace/{lesson.id}/exercises.py to the original?"):
        raise typer.Exit(1)
    bak = workspace.reset(lesson)
    prog = Progress.load()
    prog.reset(lesson.id)
    prog.save()
    console.print(
        "Restored the original exercises." + (f" Your old file is in {bak}" if bak else "")
    )


@app.command()
def doctor() -> None:
    """Check Python, tools, optional groups, services and data."""
    table = Table(title="Environment check", title_justify="left")
    for col in ("Check", "Status", "Detail", "How to fix"):
        table.add_column(col, overflow="fold")
    core_ok = True
    for c in doctor_mod.run_all():
        optional = c.name.startswith(("service:", "group:spark", "group:ai"))
        status = (
            "[green]✔[/green]" if c.ok else ("[yellow]–[/yellow]" if optional else "[red]✘[/red]")
        )
        core_ok &= c.ok or optional
        table.add_row(c.name, status, c.detail, "" if c.ok else c.fix)
    console.print(table)
    console.print(
        "[green]Core setup is ready.[/green]" if core_ok else "[red]Fix the ✘ rows above.[/red]"
    )
    raise typer.Exit(0 if core_ok else 1)


# ------------------------------------------------------------------------------ authoring


@app.command()
def validate(
    coverage: Annotated[
        bool, typer.Option("--coverage", help="Also check content coverage")
    ] = False,
) -> None:
    """Check the catalog (ids, prerequisites, files, hints) — used by CI."""
    problems = catalog_mod.validate(_cat(), coverage=coverage)
    for p in problems:
        console.print(f"[red]✘[/red] {p}")
    n = len(_cat().lessons)
    if problems:
        console.print(f"[red]{len(problems)} problem(s) across {n} lessons[/red]")
        raise typer.Exit(1)
    console.print(f"[green]✔ catalog valid — {n} lessons[/green]")


@app.command()
def verify(
    lesson_ids: Annotated[
        list[str] | None, typer.Argument(help="Lesson ids (default: all)")
    ] = None,
    track: Annotated[list[str] | None, typer.Option(help="Only these tracks")] = None,
    skip_run: Annotated[bool, typer.Option(help="Only grade, do not execute lesson.py")] = False,
    strict: Annotated[
        bool, typer.Option("--strict", help="Treat skipped lessons as failures (CI)")
    ] = False,
) -> None:
    """Instructor/CI check: lesson runs, solution passes every test, stub fails every test."""
    cat = _cat()
    try:
        lessons = [cat.get(i) for i in lesson_ids] if lesson_ids else cat.lessons
    except KeyError as exc:
        console.print(f"[red]{exc.args[0]}[/red]")
        raise typer.Exit(2) from exc
    if track:
        wanted = {t.strip() for item in track for t in item.split(",") if t.strip()}
        unknown = wanted - {t.id for t in cat.tracks}
        if unknown:
            console.print(f"[red]Unknown track(s): {', '.join(sorted(unknown))}[/red]")
            raise typer.Exit(2)
        lessons = [x for x in lessons if x.track in wanted]
    if not lessons:
        console.print("[red]No lessons selected. Nothing was verified.[/red]")
        raise typer.Exit(2)
    skipped = 0
    table = Table(title="Lesson verification", title_justify="left")
    for col in ("Lesson", "Runs", "Solution", "Stub", "Time"):
        table.add_column(col)
    failures = 0
    for lesson in lessons:
        blockers = doctor_mod.lesson_blockers(lesson)
        if blockers:
            table.add_row(
                lesson.id, f"[yellow]skipped ({blockers[0].name} missing)[/yellow]", "", "", ""
            )
            skipped += 1
            continue
        run = None if skip_run else export.run_lesson(lesson)
        runs = (
            "–"
            if run is None
            else (
                "[green]✔[/green]"
                if run.ok
                else "[red]✘ timeout[/red]"
                if run.timed_out
                else "[red]✘[/red]"
            )
        )
        sol = stub = "–"
        if lesson.graded:
            s = grader.grade(lesson, "solution")
            b = grader.grade(lesson, "stub")
            stub_ok = b.none_passed and b.skipped == 0 and b.total == s.total
            sol = (
                f"[green]✔ {s.passed}/{s.total}[/green]"
                if s.all_passed
                else f"[red]✘ {s.passed}/{s.total}[/red]"
            )
            stub = (
                f"[green]✔ 0/{b.total}[/green]"
                if stub_ok
                else f"[red]✘ {b.passed} pass, {b.skipped} skip /{b.total}[/red]"
            )
            failures += (not s.all_passed) + (not stub_ok)
            if not s.all_passed:
                console.print(f"[red]{lesson.id} solution output:[/red]\n{s.output[-2500:]}")
                reasons = sorted(
                    {t.message for t in s.tests if t.status == "skipped" and t.message}
                )
                if reasons:
                    console.print(
                        f"[yellow]{lesson.id} skip reasons:[/yellow] " + "; ".join(reasons)[:1500]
                    )
            uncovered = s.uncovered(lesson)
            if uncovered:
                failures += 1
                console.print(
                    f"[red]{lesson.id}: no test for declared exercise(s): {', '.join(uncovered)}[/red]"
                )
        if run is not None and not run.ok:
            failures += 1
            console.print(f"[red]{lesson.id} lesson.py output:[/red]\n{run.output[-2500:]}")
        table.add_row(lesson.id, runs, sol, stub, f"{run.seconds:.1f}s" if run else "")
    console.print(table)
    if strict and skipped:
        failures += skipped
        console.print(f"[red]{skipped} lesson(s) skipped. --strict treats skips as failures[/red]")
    if failures:
        console.print(f"[red]{failures} failure(s)[/red]")
        raise typer.Exit(1)
    done = len(lessons) - skipped
    extra = f", {skipped} skipped" if skipped else ""
    console.print(f"[green]✔ {done} lesson(s) verified{extra}[/green]")


@app.command()
def new(
    lesson_id: str,
    slug: str,
    title: Annotated[str, typer.Option(help="Lesson title")] = "New lesson",
) -> None:
    """Scaffold a new lesson folder that passes validate/verify out of the box."""
    from .scaffold import create

    console.print(f"Created {create(lesson_id, slug, title)}")


@app.command("docker", context_settings={"allow_extra_args": True, "ignore_unknown_options": True})
def docker_cmd(ctx: typer.Context) -> None:
    """Run any course command inside the Linux container (Java + Spark ready). E.g. `course docker verify --track 103`."""
    import shutil
    import subprocess

    from .paths import repo_root

    if not shutil.which("docker"):
        console.print(
            "[red]Docker is not installed.[/red] Use WSL2 or Databricks Free Edition instead (see 103.01)."
        )
        raise typer.Exit(1)
    root = repo_root()
    build = subprocess.run(["docker", "image", "inspect", "pyclass"], capture_output=True)
    if build.returncode != 0:
        console.print("Building the course image (first time only, a few minutes)…")
        rc = subprocess.call(
            [
                "docker",
                "build",
                "-t",
                "pyclass",
                "-f",
                str(root / "docker" / "Dockerfile"),
                str(root),
            ]
        )
        if rc:
            raise typer.Exit(rc)
    port = os.environ.get("PYCLASS_PORT", "2718")
    # Arguments are passed positionally to bash ("$@"), never re-joined into a string, so quoting survives.
    script = (
        'uv sync --locked --group spark --group ai --group jupyter -q && exec uv run course "$@"'
    )
    cmd = [
        "docker", "run", "--rm",
        *(["-it"] if sys.stdin.isatty() and sys.stdout.isatty() else []),
        "-p", f"127.0.0.1:{port}:{port}",  # editor reachable from this computer only
        "-v", f"{root.as_posix()}:/course",
        "-v", "pyclass-uv-cache:/root/.cache/uv",
        "-e", "PYCLASS_WORKSPACE=/course/workspace",
        "-e", "PYCLASS_STATE_DIR=/course/.course",
        "-e", "PYCLASS_IN_DOCKER=1",
        "-e", f"PYCLASS_PORT={port}",
        "pyclass", "bash", "-c", script, "course", *ctx.args,
    ]  # fmt: skip
    if any(a in ("start", "open") for a in ctx.args):
        console.print(
            f"When the editor starts, open [bold]http://127.0.0.1:{port}[/bold] in your browser."
        )
    raise typer.Exit(subprocess.call(cmd))


# ----------------------------------------------------------------------------------- data


@data_app.command("generate")
def data_generate(
    size: Annotated[str, typer.Option(help="tiny | small | medium | large")] = "small",
    seed: Annotated[int, typer.Option()] = 42,
    fmt: Annotated[
        list[str] | None, typer.Option("--format", help="csv, parquet, xlsx, sqlite (repeatable)")
    ] = None,
) -> None:
    """Generate the retail dataset into data/<size>/."""
    from .data import generate

    path = generate(size, seed=seed, fmts=tuple(fmt) if fmt else None, progress=True)  # type: ignore[arg-type]
    console.print(f"[green]✔ data ready in {path}[/green]")


@data_app.command("describe")
def data_describe(table: Annotated[str | None, typer.Argument()] = None) -> None:
    """Show the data dictionary."""
    from .data import describe

    df = describe()
    if table:
        df = df[df["table"] == table]
    t = Table(title="Harbor Goods data dictionary", title_justify="left")
    for col in df.columns:
        t.add_column(col)
    for row in df.itertuples(index=False):
        t.add_row(*[str(v) for v in row])
    console.print(t)


# ---------------------------------------------------------------------------------- build


@build_app.command("ipynb")
def build_ipynb(out: Annotated[Path | None, typer.Option()] = None) -> None:
    """Export every lesson to a Jupyter notebook under build/ipynb/."""
    import nbformat

    for lesson in _cat().lessons:
        nb = export.export_ipynb(lesson, out)
        nbformat.validate(nbformat.read(nb, as_version=4))
        console.print(f"✔ {nb}")


@build_app.command("site")
def build_site(
    out: Annotated[Path | None, typer.Option()] = None,
    lessons_only: Annotated[
        list[str] | None, typer.Option("--lesson", help="Only export these lesson pages")
    ] = None,
    no_export: Annotated[
        bool, typer.Option("--no-export", help="Skip lesson exports (fast preview)")
    ] = False,
) -> None:
    """Build the course website into build/site/."""
    from .site import build

    try:
        path = build(out=out, only=lessons_only, export_lessons=not no_export, log=console.print)
    except (ValueError, OSError) as exc:
        console.print(f"[red]{exc}[/red]")
        raise typer.Exit(2) from exc
    console.print(f"[green]✔ site built: {path / 'index.html'}[/green]")


if __name__ == "__main__":
    app()
