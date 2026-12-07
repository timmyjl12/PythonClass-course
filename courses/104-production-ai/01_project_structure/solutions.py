"""Reference solutions for 104.01 — Project structure & packaging."""

from __future__ import annotations

import tomllib
from keyword import iskeyword


def parse_version(s: str) -> tuple[int, int, int]:
    """Parse a semantic version string 'MAJOR.MINOR.PATCH' into a 3-tuple of ints."""
    parts = s.strip().removeprefix("v").split(".")
    if len(parts) != 3:
        raise ValueError(f"Expected MAJOR.MINOR.PATCH, got {s!r}")
    nums: list[int] = []
    for p in parts:
        if not p.isascii() or not p.isdecimal():
            raise ValueError(f"Version part must be a non-negative integer, got {p!r}")
        nums.append(int(p))
    return (nums[0], nums[1], nums[2])


def bump(version: str, part: str) -> str:
    """Increment 'major', 'minor', or 'patch' of a semantic version string."""
    major, minor, patch = parse_version(version)
    if part == "major":
        return f"{major + 1}.0.0"
    if part == "minor":
        return f"{major}.{minor + 1}.0"
    if part == "patch":
        return f"{major}.{minor}.{patch + 1}"
    raise ValueError(f"Unknown part {part!r}; expected 'major', 'minor', or 'patch'")


def validate_pyproject(toml_text: str) -> list[str]:
    """Return a list of problems found in a pyproject.toml string (empty if valid)."""
    try:
        doc = tomllib.loads(toml_text)
    except tomllib.TOMLDecodeError as exc:
        return [f"Invalid TOML: {exc}"]

    problems: list[str] = []
    project = doc.get("project")
    if not isinstance(project, dict):
        problems.append("Missing [project] table")
    else:
        for key in ("name", "version", "requires-python"):
            val = project.get(key)
            if not isinstance(val, str) or not val.strip():
                problems.append(f"Missing project.{key}")

        version = project.get("version")
        if isinstance(version, str) and version.strip():
            try:
                parse_version(version)
            except ValueError:
                problems.append("Invalid project.version: expected MAJOR.MINOR.PATCH")

    build = doc.get("build-system")
    if not isinstance(build, dict):
        problems.append("Missing [build-system] table")
    else:
        backend = build.get("build-backend")
        if not isinstance(backend, str) or not backend.strip():
            problems.append("Missing build-system.build-backend")

    return problems


def src_layout_paths(name: str) -> list[str]:
    """Return the standard relative file paths for a src-layout Python package."""
    pkg = name.strip().replace("-", "_").lower()
    if not pkg.isidentifier() or iskeyword(pkg):
        raise ValueError("Expected a name that can become a Python package")
    return sorted(
        [
            "LICENSE",
            "README.md",
            "pyproject.toml",
            f"src/{pkg}/__init__.py",
            f"src/{pkg}/core.py",
            f"tests/test_{pkg}.py",
        ]
    )
