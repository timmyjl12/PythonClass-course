"""Grader for 102.13 · Logging & configuration."""

import json
import logging


def test_get_logger(ex):
    name = "pyclass.test.102_13.basic"
    logging.getLogger(name).handlers.clear()
    log = ex.get_logger(name, logging.WARNING)
    assert isinstance(log, logging.Logger)
    assert log.level == logging.WARNING
    assert log.propagate is False
    assert len(log.handlers) == 1


def test_get_logger__no_duplicate_handlers(ex):
    name = "pyclass.test.102_13.repeat"
    logging.getLogger(name).handlers.clear()
    log1 = ex.get_logger(name, logging.INFO)
    log2 = ex.get_logger(name, logging.DEBUG)
    assert log1 is log2
    assert len(log2.handlers) == 1, "calling get_logger twice must not add a second handler"
    assert log2.level == logging.DEBUG


def test_JsonFormatter(ex):
    fmt = ex.JsonFormatter()
    record = logging.LogRecord("harbor.orders", logging.ERROR, "", 0, "failed %d", (3,), None)
    raw = fmt.format(record)
    assert "\n" not in raw, "JSON log line must be single-line"
    parsed = json.loads(raw)
    assert parsed["level"] == "ERROR"
    assert parsed["logger"] == "harbor.orders"
    assert parsed["message"] == "failed 3"


def test_load_config(ex):
    toml_text = 'host = "localhost"\nport = 8000\ndebug = false\n'
    got = ex.load_config(toml_text, {"PORT": "9090", "DEBUG": "true", "IGNORED": "x"})
    assert got == {"host": "localhost", "port": 9090, "debug": True}


def test_load_config__no_overrides(ex):
    toml_text = 'app = "harbor"\nretries = 3\n'
    assert ex.load_config(toml_text, {}) == {"app": "harbor", "retries": 3}


def test_redact(ex):
    msg = "connecting with api_key=sk-99999 and token: abc123 to harbor"
    got = ex.redact(msg)
    assert "sk-99999" not in got
    assert "abc123" not in got
    assert "api_key=***" in got
    assert "token: ***" in got


def test_redact__case_insensitive_and_safe(ex):
    assert ex.redact("PASSWORD=hunter2 ok") == "PASSWORD=*** ok"
    assert ex.redact("order_id=42 status=completed") == "order_id=42 status=completed"
