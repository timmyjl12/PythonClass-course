"""Grader for 000.04. Each test is named test_<exercise> or test_<exercise>__<detail>."""

import pytest


def test_exception_name(ex):
    assert ex.exception_name(lambda: 1 / 0) == "ZeroDivisionError"
    assert ex.exception_name(lambda: int("abc")) == "ValueError"
    assert ex.exception_name(lambda: [][0]) == "IndexError"


def test_exception_name__no_error(ex):
    assert ex.exception_name(lambda: 2 + 2) is None, "return None when func() succeeds"


def test_last_frame_line(ex):
    tb = (
        "Traceback (most recent call last):\n"
        '  File "app.py", line 12, in main\n'
        "    run()\n"
        '  File "helpers.py", line 48, in run\n'
        "    return 1 / 0\n"
        "ZeroDivisionError: division by zero"
    )
    assert ex.last_frame_line(tb) == 48


def test_last_frame_line__single_frame(ex):
    tb = '  File "script.py", line 3, in <module>\nNameError: name x is not defined'
    assert ex.last_frame_line(tb) == 3


def test_last_frame_line__missing_raises(ex):
    with pytest.raises(ValueError):
        ex.last_frame_line("not a traceback at all")


def test_explain(ex):
    for name in (
        "NameError",
        "TypeError",
        "KeyError",
        "IndexError",
        "ValueError",
        "ZeroDivisionError",
    ):
        msg = ex.explain(name)
        assert isinstance(msg, str) and len(msg.strip()) > 10, (
            f"explain({name!r}) should return a short plain-English sentence"
        )
        assert "\n" not in msg, "explain() should return a single line"


def test_explain__error_specific(ex):
    concepts = {
        "NameError": ("name", "variable", "defined", "typo"),
        "TypeError": ("type", "incompatible", "operand"),
        "KeyError": ("key", "dict", "column"),
        "IndexError": ("index", "position", "range", "list", "sequence"),
        "ValueError": ("value", "invalid", "convert"),
        "ZeroDivisionError": ("zero", "0", "divid"),
    }
    seen = set()
    for name, keywords in concepts.items():
        msg = ex.explain(name).strip().lower()
        assert any(kw in msg for kw in keywords), (
            f"explain({name!r}) must mention its specific cause"
        )
        seen.add(msg)
    assert len(seen) == len(concepts), "each error must have a distinct explanation"


def test_explain__unknown_raises_key_error(ex):
    with pytest.raises(KeyError):
        ex.explain("MadeUpError")
