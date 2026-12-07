"""102.13 · Logging & configuration — reference solutions."""

from __future__ import annotations

import json
import logging
import re
import tomllib
from typing import Any

_SECRET_RE = re.compile(
    r"(\b(?:api_key|token|password|secret)\s*[:=]\s*)(\S+)",
    re.IGNORECASE,
)


def get_logger(name: str, level: int = logging.INFO) -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(level)
    logger.propagate = False
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(levelname)s %(name)s: %(message)s"))
        logger.addHandler(handler)
    return logger


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        return json.dumps(payload)


def _coerce_like(raw: str, template: Any) -> Any:
    if isinstance(template, bool):
        return raw.strip().lower() in {"1", "true", "yes", "on"}
    if isinstance(template, int):
        return int(raw)
    if isinstance(template, float):
        return float(raw)
    return raw


def load_config(toml_text: str, env: dict[str, str]) -> dict[str, Any]:
    cfg: dict[str, Any] = tomllib.loads(toml_text)
    for key, value in list(cfg.items()):
        env_key = key.upper()
        if env_key in env:
            cfg[key] = _coerce_like(env[env_key], value)
    return cfg


def redact(text: str) -> str:
    return _SECRET_RE.sub(r"\1***", text)
