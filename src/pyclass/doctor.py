"""Environment checks for `course doctor` and for lessons that need optional groups/services (R1, R3)."""

from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
from dataclasses import dataclass

from .catalog import Lesson

# One importable probe module per dependency group.
GROUP_PROBES: dict[str, tuple[str, ...]] = {
    "core": (
        "marimo",
        "pandas",
        "numpy",
        "pyarrow",
        "openpyxl",
        "matplotlib",
        "plotly",
        "typer",
        "pytest",
    ),
    "data": (
        "duckdb",
        "polars",
        "seaborn",
        "sklearn",
        "statsmodels",
        "pydantic",
        "pandera",
        "httpx",
    ),
    "web": ("fastapi", "uvicorn"),
    "spark": ("pyspark", "delta"),
    "ai": ("mlflow",),
}
INSTALL_HINT = {
    "core": "uv sync",
    "data": "uv sync  (the data group is installed by default)",
    "web": "uv sync  (the web group is installed by default)",
    "spark": "uv sync --inexact --group spark   (also needs Java 17+: https://adoptium.net)",
    "ai": "uv sync --inexact --group ai",
}


@dataclass
class Check:
    name: str
    ok: bool
    detail: str
    fix: str = ""


def has_module(name: str) -> bool:
    return importlib.util.find_spec(name) is not None


def group_missing(group: str) -> list[str]:
    return [m for m in GROUP_PROBES.get(group, ()) if not has_module(m)]


def java_version() -> str | None:
    java = shutil.which("java")
    if not java:
        return None
    try:
        out = subprocess.run([java, "-version"], capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.SubprocessError):
        return None
    text = (out.stderr or out.stdout).strip().splitlines()
    return text[0] if text else "unknown"


# Services a lesson's GRADER depends on. When missing, the lesson is skipped as a whole (not failed).
HARD_SERVICES = {"spark"}


def service_available(name: str) -> tuple[bool, str]:
    if name == "spark":
        from .spark import why_unavailable

        reason = why_unavailable()
        return (reason is None, reason or "local Spark can run")
    if name == "java":
        v = java_version()
        return (v is not None, v or "java not found on PATH")
    if name == "docker":
        return (
            shutil.which("docker") is not None,
            "docker CLI " + ("found" if shutil.which("docker") else "not found"),
        )
    if name == "postgres":
        import os

        ok = bool(os.environ.get("PYCLASS_PG_URL"))
        return ok, "PYCLASS_PG_URL set" if ok else "PYCLASS_PG_URL not set"
    if name == "llm":
        import os

        ok = bool(os.environ.get("PYCLASS_LLM_API_KEY"))
        return ok, "real LLM configured" if ok else "using offline MockLLM"
    return False, f"unknown service {name}"


def lesson_blockers(lesson: Lesson) -> list[Check]:
    """Missing groups or hard services for a lesson. Soft services (docker, postgres, llm) are skipped in-lesson."""
    out = []
    for g in lesson.groups:
        missing = group_missing(g)
        if missing:
            out.append(Check(f"group:{g}", False, "missing " + ", ".join(missing), INSTALL_HINT[g]))
    if not out:
        for svc in HARD_SERVICES & set(lesson.requires):
            ok, detail = service_available(svc)
            if not ok:
                out.append(
                    Check(
                        f"service:{svc}", False, detail, "uv run course docker start " + lesson.id
                    )
                )
    return out


def run_all() -> list[Check]:
    checks = [
        Check(
            "python",
            sys.version_info >= (3, 12),
            sys.version.split()[0],
            "Install Python 3.12+ via `uv python install 3.12`",
        ),
        Check(
            "uv",
            shutil.which("uv") is not None,
            shutil.which("uv") or "not on PATH",
            "https://docs.astral.sh/uv/getting-started/installation/",
        ),
        Check(
            "git",
            shutil.which("git") is not None,
            shutil.which("git") or "not on PATH",
            "https://git-scm.com/downloads",
        ),
    ]
    for g in GROUP_PROBES:
        missing = group_missing(g)
        checks.append(
            Check(
                f"group:{g}",
                not missing,
                "ok" if not missing else "missing " + ", ".join(missing),
                INSTALL_HINT[g],
            )
        )
    for svc, why in (
        ("java", "103 Spark lessons"),
        ("docker", "104.06 and optional 102.06"),
        ("postgres", "optional live part of 102.06"),
        ("llm", "optional real-provider mode in 104"),
    ):
        ok, detail = service_available(svc)
        checks.append(Check(f"service:{svc}", ok, f"{detail} — used by {why}", ""))
    from .data.build import is_present

    tiny = is_present("tiny", "clean", "csv")
    checks.append(
        Check(
            "data:tiny",
            tiny,
            "committed sample data" if tiny else "missing",
            "course data generate --size tiny",
        )
    )
    return checks
