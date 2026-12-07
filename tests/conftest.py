from __future__ import annotations

import shutil
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
PILOT = REPO / "courses" / "101-fundamentals" / "04_collections"


@pytest.fixture
def isolated_state(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Point workspace and progress at a temp dir so tests never touch a learner's real files."""
    monkeypatch.setenv("PYCLASS_WORKSPACE", str(tmp_path / "workspace"))
    monkeypatch.setenv("PYCLASS_STATE_DIR", str(tmp_path / "state"))
    return tmp_path


@pytest.fixture
def mini_repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A throwaway course repo with three copies of the pilot lesson (for catalog/progress logic)."""
    root = tmp_path / "repo"
    (root / "courses" / "101-fundamentals").mkdir(parents=True)
    (root / "curriculum.toml").write_text(
        '[course]\ntitle = "Mini"\n\n[[tracks]]\nid = "101"\ndir = "101-fundamentals"\ntitle = "F"\nsummary = "s"\n',
        encoding="utf-8",
    )
    for n, pre in ((1, "[]"), (2, '["101.01"]'), (3, '["101.02"]')):
        dest = root / "courses" / "101-fundamentals" / f"{n:02d}_lesson{n}"
        shutil.copytree(PILOT, dest, ignore=shutil.ignore_patterns("__pycache__"))
        toml = (dest / "lesson.toml").read_text(encoding="utf-8")
        toml = toml.replace('id = "101.04"', f'id = "101.{n:02d}"')
        toml = "\n".join(
            f"prerequisites = {pre}" if line.startswith("prerequisites") else line
            for line in toml.splitlines()
        )
        (dest / "lesson.toml").write_text(toml, encoding="utf-8")
    shutil.copy(REPO / "courses" / "conftest.py", root / "courses" / "conftest.py")
    monkeypatch.setenv("PYCLASS_ROOT", str(root))
    monkeypatch.setenv("PYCLASS_DATA_DIR", str(REPO / "data"))
    monkeypatch.setenv("PYCLASS_WORKSPACE", str(tmp_path / "workspace"))
    monkeypatch.setenv("PYCLASS_STATE_DIR", str(tmp_path / "state"))
    return root
