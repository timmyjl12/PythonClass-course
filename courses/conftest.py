"""Shared pytest fixture for every lesson grader.

Each lesson's ``test_exercises.py`` asks for the ``ex`` fixture. That fixture is the exercises module
picked by ``PYCLASS_TARGET``:

- ``workspace`` (default): the learner's copy in ``workspace/<lesson-id>/exercises.py``
- ``solution``: the reference ``solutions.py`` next to the test (CI proves all tests pass)
- ``stub``: the untouched ``exercises.py`` next to the test (CI proves every test fails)
"""

from __future__ import annotations

import importlib.util
import os
import sys
import tomllib
from pathlib import Path
from types import ModuleType

import pytest


def _lesson_id(lesson_dir: Path) -> str:
    return tomllib.loads((lesson_dir / "lesson.toml").read_text(encoding="utf-8"))["id"]


def resolve_target(lesson_dir: Path) -> Path:
    target = os.environ.get("PYCLASS_TARGET", "workspace")
    if target == "solution":
        return lesson_dir / "solutions.py"
    if target == "stub":
        return lesson_dir / "exercises.py"
    if target == "workspace":
        from pyclass.paths import workspace_root

        return workspace_root() / _lesson_id(lesson_dir) / "exercises.py"
    raise ValueError(f"PYCLASS_TARGET must be workspace|solution|stub, got {target!r}")


def _import(path: Path) -> ModuleType:
    if not path.exists():
        pytest.fail(f"{path} does not exist. Run `course start <lesson>` first.", pytrace=False)
    name = f"_pyclass_ex_{abs(hash(str(path.resolve())))}"
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    # Register before executing: dataclasses, typing.get_type_hints and pickle look modules up by name.
    sys.modules[name] = module
    sys.path.insert(0, str(path.parent))
    try:
        spec.loader.exec_module(module)
    except BaseException:
        sys.modules.pop(name, None)
        raise
    finally:
        sys.path.remove(str(path.parent))
    return module


@pytest.fixture(scope="module")
def ex(request: pytest.FixtureRequest) -> ModuleType:
    """The exercises module under test (learner workspace, reference solution, or stub)."""
    return _import(resolve_target(Path(request.path).parent))
