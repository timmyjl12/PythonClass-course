"""102.13 · Logging & configuration — exercises.

Work in workspace/102.13/exercises.py, then run `uv run course check 102.13`.
"""

from __future__ import annotations

import logging
from typing import Any


def get_logger(name: str, level: int = logging.INFO) -> logging.Logger:
    """Return a configured logger without adding duplicate handlers on repeat calls.

    Requirements:
    - Set the logger's level to ``level``.
    - Set ``logger.propagate = False``.
    - If the logger has no handlers yet, attach one ``logging.StreamHandler``.
    - Calling ``get_logger(name, ...)`` twice must still leave exactly one handler.

    >>> log = get_logger("harbor.demo", logging.WARNING)
    >>> len(log.handlers)
    1
    """
    raise NotImplementedError


class JsonFormatter(logging.Formatter):
    """Format a ``logging.LogRecord`` as a single-line JSON string.

    The JSON object must include at least:
    - ``level``: ``record.levelname``
    - ``logger``: ``record.name``
    - ``message``: ``record.getMessage()``

    >>> rec = logging.LogRecord("harbor", logging.INFO, "", 0, "loaded %d", (5,), None)
    >>> JsonFormatter().format(rec)
    '{"level": "INFO", "logger": "harbor", "message": "loaded 5"}'
    """

    def format(self, record: logging.LogRecord) -> str:
        raise NotImplementedError


def load_config(toml_text: str, env: dict[str, str]) -> dict[str, Any]:
    """Parse flat TOML settings and apply environment-variable overrides.

    For every key ``k`` in the parsed TOML table, if ``k.upper()`` is present in
    ``env``, replace its value with ``env[k.upper()]`` (preserving the original
    type for ``bool``, ``int``, and ``float`` values when possible).
    Keys in ``env`` that do not appear in the TOML are ignored.

    >>> load_config('host = "localhost"\nport = 8000', {"PORT": "9000"})
    {'host': 'localhost', 'port': 9000}
    """
    raise NotImplementedError


def redact(text: str) -> str:
    """Mask secret values in ``text`` by replacing them with ``***``.

    Any ``key=value`` or ``key: value`` pair (case-insensitive) where ``key`` is
    one of ``api_key``, ``token``, ``password``, or ``secret`` has its value
    (non-whitespace characters) replaced with ``***``.

    >>> redact("connected with api_key=sk-12345 to db")
    'connected with api_key=*** to db'
    """
    raise NotImplementedError
