"""Grader for lesson 104.02 — Code quality."""

from __future__ import annotations


def test_fix_style(ex):
    messy = "def add(a,b):\n  return a+b\n"
    formatted = ex.fix_style(messy)
    assert formatted == "def add(a, b):\n    return a + b\n"


def test_fix_style__idempotent(ex):
    clean = "x = [1, 2, 3]\n"
    assert ex.fix_style(clean) == clean


def test_count_todo(ex):
    src = (
        "# TODO: refactor\n"
        "x = 'TODO inside string'\n"
        "y = 1  # todo: check bounds; TODO later\n"
        "# TODOLIST is a different word\n"
    )
    assert ex.count_todo(src) == 2, "Count each TODO comment once; ignore strings and longer words"


def test_count_todo__empty(ex):
    assert ex.count_todo("x = 42\n") == 0


def test_cyclomatic_estimate__simple(ex):
    assert ex.cyclomatic_estimate("def f(x):\n    return x + 1\n") == 1


def test_cyclomatic_estimate__branches(ex):
    src = (
        "def classify(x):\n"
        "    if x > 0 and x < 10:\n"
        "        return 'small'\n"
        "    for i in range(x):\n"
        "        pass\n"
        "    return 'other'\n"
    )
    # 1 base + 1 If + 1 BoolOp (2 values -> +1) + 1 For = 4
    assert ex.cyclomatic_estimate(src) == 4


def test_precommit_config(ex):
    cfg = ex.precommit_config()
    assert isinstance(cfg, dict)
    assert "repos" in cfg and isinstance(cfg["repos"], list) and len(cfg["repos"]) >= 1
    hook_ids = set()
    for repo in cfg["repos"]:
        assert "repo" in repo and "rev" in repo and "hooks" in repo
        for hook in repo["hooks"]:
            hook_ids.add(hook["id"])
    assert any(
        r["repo"] == "https://github.com/astral-sh/ruff-pre-commit" and r["rev"]
        for r in cfg["repos"]
    ), "Pin a revision of the Ruff hooks repository"
    assert "ruff-format" in hook_ids, f"missing ruff-format hook: {hook_ids}"
    assert "ruff" in hook_ids or "ruff-check" in hook_ids, f"missing ruff lint hook: {hook_ids}"
