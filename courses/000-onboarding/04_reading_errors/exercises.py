"""000.04 · Reading errors & asking for help — exercises.

Work in workspace/000.04/exercises.py (created by `uv run course start 000.04`).
Replace each `raise NotImplementedError` with your code, then run `uv run course check 000.04`.
"""

from collections.abc import Callable
from typing import Any


def exception_name(func: Callable[[], Any]) -> str | None:
    """Call ``func()`` and return the exception class name if it raises, or ``None`` if it succeeds.

    >>> exception_name(lambda: 1 / 0)
    'ZeroDivisionError'
    >>> exception_name(lambda: 1 + 1)
    """
    raise NotImplementedError


def last_frame_line(traceback_text: str) -> int:
    """Return the line number (as an int) of the last ``File "...", line N`` entry in a traceback.

    Raise ``ValueError`` if no ``File ..., line N`` entry is found.

    >>> tb = 'Traceback (most recent call last):\n  File "app.py", line 12, in main\n    run()\n  File "app.py", line 42, in run\n    return 1 / 0\nZeroDivisionError: division by zero'
    >>> last_frame_line(tb)
    42
    """
    raise NotImplementedError


def explain(error_name: str) -> str:
    """Return a non-empty plain-English explanation for one of the 6 core errors.

    Supported names: ``NameError``, ``TypeError``, ``KeyError``, ``IndexError``,
    ``ValueError``, ``ZeroDivisionError``.
    Raise ``KeyError`` for any unknown error name.

    >>> bool(explain("NameError"))
    True
    """
    raise NotImplementedError
