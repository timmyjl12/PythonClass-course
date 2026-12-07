"""Execute and export lessons: headless runs (V3), Jupyter .ipynb (R7), and HTML/WASM pages for the site."""

from __future__ import annotations

import os
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

from .catalog import Lesson
from .paths import build_root, repo_root


@dataclass
class RunResult:
    lesson_id: str
    ok: bool
    seconds: float
    output: str
    timed_out: bool = False


def _env() -> dict[str, str]:
    from .grader import offline_env

    return offline_env(PYCLASS_HEADLESS="1", MPLBACKEND="Agg")


def lint_lesson(lesson: Lesson) -> tuple[bool, str]:
    """`marimo check --strict`: catches structural notebook problems (e.g. a name defined in two cells)."""
    proc = _marimo("check", "--strict", str(lesson.file("lesson.py")), cwd=lesson.dir, timeout=120)
    return proc.returncode == 0, proc.stdout + proc.stderr


def run_lesson(lesson: Lesson, timeout: int | None = None) -> RunResult:
    """Lint, then run lesson.py as a plain script (marimo apps exit non-zero when a cell raises)."""
    limit = timeout or lesson.max_seconds
    t0 = time.perf_counter()
    ok, out = lint_lesson(lesson)
    if not ok:
        return RunResult(lesson.id, False, time.perf_counter() - t0, "marimo check failed:\n" + out)
    try:
        proc = subprocess.run(
            [sys.executable, str(lesson.file("lesson.py"))],
            capture_output=True,
            text=True,
            cwd=lesson.dir,
            env=_env(),
            timeout=limit,
            encoding="utf-8",
            errors="replace",
        )
    except subprocess.TimeoutExpired as exc:
        return RunResult(lesson.id, False, time.perf_counter() - t0, str(exc), timed_out=True)
    return RunResult(
        lesson.id, proc.returncode == 0, time.perf_counter() - t0, proc.stdout + proc.stderr
    )


def _marimo(*args: str, cwd: Path, timeout: int = 600) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "marimo", *args],
        capture_output=True,
        text=True,
        cwd=cwd,
        env=_env(),
        timeout=timeout,
        encoding="utf-8",
        errors="replace",
    )


def export_ipynb(
    lesson: Lesson, out_dir: Path | None = None, include_outputs: bool = False
) -> Path:
    out_dir = out_dir or build_root() / "ipynb"
    out = out_dir / f"{lesson.id}_{lesson.slug[3:]}.ipynb"
    out.parent.mkdir(parents=True, exist_ok=True)
    args = [
        "export",
        "ipynb",
        str(lesson.file("lesson.py")),
        "-o",
        str(out),
        "--sort",
        "top-down",
        "--force",
    ]
    if include_outputs:
        args.append("--include-outputs")
    proc = _marimo(*args, cwd=lesson.dir)
    if proc.returncode != 0 or not out.exists():
        raise RuntimeError(f"ipynb export failed for {lesson.id}:\n{proc.stdout}{proc.stderr}")
    return out


def export_page(lesson: Lesson, out_dir: Path) -> Path:
    """Export a lesson for the website. Static HTML (executed outputs) or an interactive WASM app."""
    out_dir.mkdir(parents=True, exist_ok=True)
    if lesson.export == "wasm":
        target = out_dir / lesson.id
        proc = _marimo(
            "export",
            "html-wasm",
            str(lesson.file("lesson.py")),
            "-o",
            str(target),
            "--mode",
            "edit",
            "--force",
            cwd=lesson.dir,
        )
        result = target / "index.html"
    else:
        result = out_dir / f"{lesson.id}.html"
        proc = _marimo(
            "export",
            "html",
            str(lesson.file("lesson.py")),
            "-o",
            str(result),
            "--force",
            cwd=lesson.dir,
            timeout=max(600, lesson.max_seconds * 3),
        )
    if proc.returncode != 0 or not result.exists():
        raise RuntimeError(f"page export failed for {lesson.id}:\n{proc.stdout}{proc.stderr}")
    if lesson.export == "html" and "application/vnd.marimo+error" in result.read_text(
        encoding="utf-8"
    ):
        raise RuntimeError(
            f"page export for {lesson.id} contains a cell error. Run `course verify {lesson.id}`"
        )
    return result


def _server_args() -> list[str]:
    """Inside the course container the editor must listen on all interfaces of the *container*.

    `course docker` publishes the port on the host's loopback only (127.0.0.1), so this is not exposed
    to the network.
    """
    if os.environ.get("PYCLASS_IN_DOCKER"):
        return ["--host", "0.0.0.0", "--port", os.environ.get("PYCLASS_PORT", "2718"), "--headless"]
    return []


def open_marimo(lesson: Lesson, path: Path | None = None) -> int:
    """Open the lesson in the marimo editor (blocks until the learner closes it)."""
    target = path or lesson.file("lesson.py")
    cmd = [sys.executable, "-m", "marimo", "edit", str(target), *_server_args()]
    return subprocess.call(cmd, cwd=repo_root())


def open_jupyter(lesson: Lesson) -> int:
    import importlib.util

    if importlib.util.find_spec("jupyterlab") is None:
        print("JupyterLab is not installed. Run: uv sync --inexact --group jupyter")
        return 1
    nb = export_ipynb(lesson, build_root() / "ipynb")
    extra = []
    if os.environ.get("PYCLASS_IN_DOCKER"):
        extra = [
            "--ip",
            "0.0.0.0",
            "--port",
            os.environ.get("PYCLASS_PORT", "2718"),
            "--no-browser",
            "--allow-root",
        ]
    return subprocess.call(
        [sys.executable, "-m", "jupyter", "lab", str(nb), *extra], cwd=repo_root()
    )
