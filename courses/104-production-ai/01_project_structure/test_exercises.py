"""Grader for lesson 104.01 — Project structure & packaging."""

from __future__ import annotations

import pytest


def test_parse_version(ex):
    assert ex.parse_version("2.0.0") == (2, 0, 0)
    assert ex.parse_version("0.14.3") == (0, 14, 3)
    assert ex.parse_version("  v1.2.3  ") == (1, 2, 3)


def test_parse_version__invalid(ex):
    with pytest.raises(ValueError):
        ex.parse_version("1.2")
    with pytest.raises(ValueError):
        ex.parse_version("1.2.a")
    with pytest.raises(ValueError):
        ex.parse_version("-1.0.0")
    with pytest.raises(ValueError):
        ex.parse_version("1.2.3-rc.1")


def test_bump(ex):
    assert ex.bump("1.2.3", "patch") == "1.2.4"
    assert ex.bump("1.2.3", "minor") == "1.3.0"
    assert ex.bump("1.2.3", "major") == "2.0.0"


def test_bump__invalid_part(ex):
    with pytest.raises(ValueError):
        ex.bump("1.2.3", "alpha")


def test_validate_pyproject__valid(ex):
    good = """
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "harbor-tools"
version = "0.1.0"
requires-python = ">=3.12"
"""
    assert ex.validate_pyproject(good) == []


def test_validate_pyproject__missing_fields(ex):
    bad = '[project]\nname = "only-name"\n'
    problems = ex.validate_pyproject(bad)
    assert isinstance(problems, list)
    for field in ("version", "requires-python", "build-system"):
        assert any(field in problem for problem in problems), f"Report missing {field}: {problems}"


def test_validate_pyproject__invalid_toml(ex):
    problems = ex.validate_pyproject("[project\nname = broken")
    assert len(problems) >= 1


def test_validate_pyproject__invalid_version_and_backend(ex):
    bad = (
        '[project]\nname = "harbor"\nversion = "beta"\nrequires-python = ">=3.12"\n[build-system]\n'
    )
    problems = ex.validate_pyproject(bad)
    assert any("version" in problem for problem in problems), "Report the invalid version"
    assert any("build-backend" in problem for problem in problems), "Report the missing backend"


def test_src_layout_paths(ex):
    paths = ex.src_layout_paths("harbor-tools")
    assert paths == [
        "LICENSE",
        "README.md",
        "pyproject.toml",
        "src/harbor_tools/__init__.py",
        "src/harbor_tools/core.py",
        "tests/test_harbor_tools.py",
    ]


def test_src_layout_paths__underscores(ex):
    paths = ex.src_layout_paths("My_Pkg")
    assert "src/my_pkg/__init__.py" in paths
    assert "tests/test_my_pkg.py" in paths


def test_src_layout_paths__invalid(ex):
    for name in (" ", "bad/path", "class"):
        with pytest.raises(ValueError):
            ex.src_layout_paths(name)
