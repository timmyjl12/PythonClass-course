import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import io
    import json
    import logging
    import re
    import sqlite3
    import tempfile
    import tomllib
    from pathlib import Path

    import marimo as mo

    from pyclass import data
    from pyclass import lesson as L

    return L, Path, data, io, json, logging, mo, re, sqlite3, tempfile, tomllib


@app.cell
def _(L):
    L.header("102.13")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Why `logging` beats `print()`

    `print()` works for a five-line scratch script, then breaks down fast:

    - You cannot silence debug output without deleting lines of code.
    - Messages lack timestamps, severity levels, and which module emitted them.
    - Libraries that call `print()` pollute the stdout of every program that imports them (breaking pipes and JSON output).

    Python's standard `logging` module solves all three. Every log record has a **level**:
    `DEBUG` (10) < `INFO` (20) < `WARNING` (30) < `ERROR` (40) < `CRITICAL` (50).
    """)
    return


@app.cell
def _(mo):
    level_choice = mo.ui.dropdown(
        options=["DEBUG", "INFO", "WARNING", "ERROR"],
        value="INFO",
        label="Minimum log level",
    )
    level_choice
    return (level_choice,)


@app.cell
def _(io, level_choice, logging):
    _buf = io.StringIO()
    _log = logging.getLogger("harbor.lesson.levels")
    _log.handlers.clear()
    _log.propagate = False
    _log.setLevel(getattr(logging, level_choice.value))

    _h = logging.StreamHandler(_buf)
    _h.setFormatter(logging.Formatter("%(levelname)-7s | %(name)s | %(message)s"))
    _log.addHandler(_h)

    _log.debug("Loaded 200 rows from orders.csv")
    _log.info("Order import finished")
    _log.warning("3 orders had missing promo_code")
    _log.error("Failed to reach warehouse API")

    print(_buf.getvalue().strip())
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 1 · One logger per module, handlers, and formatters

    In real modules, create a module-level logger with `log = logging.getLogger(__name__)`. That gives every
    message the module's dotted path (`harbor.ingest`, `harbor.pricing`, …).

    - **Logger**: receives your `log.info(...)` calls and filters by level.
    - **Handler**: decides *where* records go (`StreamHandler` for console, `FileHandler` for disk).
    - **Formatter**: decides *how* each record looks.

    Notice the lazy `%` formatting (`log.info("inserted %d rows", n)`): if `INFO` is disabled, Python skips
    formatting the string altogether.
    """)
    return


@app.cell
def _(Path, data, logging, sqlite3, tempfile):
    # Modernised from 102/intermediate_sqlite_logging_demo.ipynb: log to a file in a temp directory
    _products = data.load("products").head(4)
    with tempfile.TemporaryDirectory() as _tmp:
        _log_path = Path(_tmp) / "harbor_import.log"
        _db_path = Path(_tmp) / "harbor.db"

        _file_log = logging.getLogger("harbor.lesson.sqlite")
        _file_log.handlers.clear()
        _file_log.propagate = False
        _file_log.setLevel(logging.INFO)
        _fh = logging.FileHandler(_log_path, encoding="utf-8")
        _fh.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
        _file_log.addHandler(_fh)

        _con = sqlite3.connect(_db_path)
        try:
            with _con:
                _con.execute("CREATE TABLE items (id TEXT PRIMARY KEY, name TEXT)")
                _rows = [(str(r.product_id), str(r.product_name)) for r in _products.itertuples()]
                _con.executemany("INSERT INTO items(id, name) VALUES(?, ?)", _rows)
                _file_log.info("Inserted %d Harbor products into SQLite", len(_rows))
        finally:
            _con.close()

        _fh.close()
        _file_log.handlers.clear()
        print(_log_path.read_text(encoding="utf-8").strip())
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 2 · Structured (JSON) logs

    When logs are shipped to Datadog, CloudWatch, or Elastic, plain text is hard to query. A custom
    `logging.Formatter` that outputs one JSON object per line makes every field searchable.
    """)
    return


@app.cell
def _(io, json, logging):
    class _DemoJsonFormatter(logging.Formatter):
        def format(self, record: logging.LogRecord) -> str:
            return json.dumps(
                {
                    "level": record.levelname,
                    "logger": record.name,
                    "message": record.getMessage(),
                }
            )

    _stream = io.StringIO()
    _jlog = logging.getLogger("harbor.lesson.json")
    _jlog.handlers.clear()
    _jlog.propagate = False
    _jlog.setLevel(logging.INFO)
    _jh = logging.StreamHandler(_stream)
    _jh.setFormatter(_DemoJsonFormatter())
    _jlog.addHandler(_jh)

    _jlog.info("Synced %d orders", 128)
    _jlog.warning("Slow response from %s", "payments")
    print(_stream.getvalue().strip())
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 3 · Configuration: TOML, environment variables, and `.env`

    Hard-coding hosts, ports, or flags inside `.py` files forces you to edit code for every environment
    (laptop, staging, production). Instead, **layer** configuration with clear precedence:

    1. **Defaults** in a checked-in config file (e.g. `config.toml`, read with stdlib `tomllib` in Python 3.11+).
    2. **Environment variables** (e.g. `PORT=9000`) override the file.
    3. **CLI flags** (next lesson!) override environment variables.

    On a developer laptop, `.env` files hold local environment variables and are **always** listed in `.gitignore`.
    For larger apps, `pydantic-settings` combines `.env` loading with type validation automatically.
    """)
    return


@app.cell
def _(tomllib):
    _toml_text = """
    app_name = "harbor-sync"
    port = 8000
    debug = false
    """
    _defaults = tomllib.loads(_toml_text)
    _fake_env = {"PORT": "9000", "DEBUG": "true"}

    _merged = dict(_defaults)
    for _k, _v in _defaults.items():
        if _k.upper() in _fake_env:
            _raw = _fake_env[_k.upper()]
            if isinstance(_v, bool):
                _merged[_k] = _raw.lower() in {"1", "true", "yes"}
            elif isinstance(_v, int):
                _merged[_k] = int(_raw)
            else:
                _merged[_k] = _raw

    print("Defaults:", _defaults)
    print("Merged:  ", _merged)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 4 · Secrets never belong in code or logs

    Never commit API keys, database passwords, or tokens to Git — and never print them to logs. Read
    secrets from environment variables (or a secret manager) and **redact** them before logging request
    strings or config dumps.
    """)
    return


@app.cell
def _(re):
    _pattern = re.compile(r"(\b(?:api_key|token|password|secret)\s*[:=]\s*)(\S+)", re.IGNORECASE)
    _sample = "POST /sync api_key=FAKE-KEY-123 token: FAKE-TOKEN status=200"  # gitleaks:allow (fake demo values)
    print("Before:", _sample)
    print("After: ", _pattern.sub(r"\1***", _sample))
    return


@app.cell
def _(L):
    q_precedence = L.quiz(
        "In standard twelve-factor configuration, which source should win when both are set?",
        [
            "The default value in config.toml",
            "An environment variable set by the deployment platform",
            "A comment in the README",
        ],
        answer="An environment variable set by the deployment platform",
        why="Environment variables override checked-in defaults so the same code runs across dev, staging, and prod.",
    )
    q_precedence.ui
    return (q_precedence,)


@app.cell
def _(q_precedence):
    q_precedence.feedback()
    return


@app.cell
def _(L):
    L.mistakes(
        [
            (
                "Calling `logger.addHandler(...)` every time a function runs",
                "Each call appends another handler, so every log line prints 2x, 3x, 4x. Check `if not logger.handlers:` first.",
            ),
            (
                "Using `print()` inside reusable library code",
                "Use `logging.getLogger(__name__)` so callers control verbosity and destination.",
            ),
            (
                "Committing `.env` or logging raw `os.environ`",
                "Add `.env` to `.gitignore` and redact `api_key`, `token`, `password`, and `secret` fields before logging.",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("102.13")
    return


if __name__ == "__main__":
    app.run()
