"""000.04 · Reading errors & asking for help — reference solutions."""

from __future__ import annotations

import re
from collections.abc import Callable
from typing import Any

_EXPLANATIONS: dict[str, str] = {
    "NameError": "You used a variable or function name that has not been defined yet.",
    "TypeError": "An operation received a value of the wrong type (for example, adding a string and an int).",
    "KeyError": "You looked up a key that does not exist in a dictionary or DataFrame.",
    "IndexError": "You asked for a position past the end (or before the start) of a list or sequence.",
    "ValueError": "The type was right, but the value itself was invalid (for example, int('abc')).",
    "ZeroDivisionError": "You tried to divide a number by zero.",
}


def exception_name(func: Callable[[], Any]) -> str | None:
    """Call ``func()`` and return the exception class name, or ``None`` if it succeeds."""
    try:
        func()
    except Exception as exc:
        return type(exc).__name__
    return None


def last_frame_line(traceback_text: str) -> int:
    """Return the line number from the LAST ``File "...", line N`` entry in ``traceback_text``."""
    matches = re.findall(r'File "[^"]+", line (\d+)', traceback_text)
    if not matches:
        raise ValueError("No traceback frame with a line number found")
    return int(matches[-1])


def explain(error_name: str) -> str:
    """Return a one-line plain-English explanation for a common Python exception."""
    return _EXPLANATIONS[error_name]
