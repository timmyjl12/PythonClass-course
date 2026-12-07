"""Exercises for 104.06 — Docker."""


def dockerfile(python_version: str, app_module: str) -> str:
    """Generate a Dockerfile for a locked, uv-packaged FastAPI app.

    Accept a Python major.minor tag and a dotted Python module supplying `app`.
    Raise ValueError on malformed inputs. Use matching Python versions in two
    stages, sync uv.lock in the build stage without dev dependencies, then copy
    the environment into the runtime stage and run as a non-root user. Listen on
    0.0.0.0:8000 via an exec-form CMD, with `<app_module>:app` as the target.
    Do not run Docker; return text with a trailing newline.

    >>> 'harbor.api:app' in dockerfile('3.12', 'harbor.api')
    True
    """
    raise NotImplementedError


def lint_dockerfile(text: str) -> list[str]:
    r"""Check a simple Dockerfile (one instruction per line) and report problems.

    Ignore blank lines and full-line comments. Instruction names are case-insensitive.
    Report these codes in this order: 'missing-from' if there is no stage; 'root-user'
    if the last stage has no USER or its last USER names root or numeric UID 0
    (possibly with a group suffix); 'exec-cmd' if the final stage's last CMD is absent
    or not a nonempty JSON array of strings. With no FROM, return only 'missing-from'.

    >>> lint_dockerfile('FROM python:3.12-slim\nCMD python app.py')
    ['root-user', 'exec-cmd']
    """
    raise NotImplementedError


def compose_services() -> dict:
    """Return a Compose configuration as a dict, not running services.

    `services.app` builds from '.' and maps host port 8000 to container port 8000.
    It waits for `services.db` via the `service_healthy` dependency condition.
    `db` uses `postgres:16`, database `harbor`, and a `pg_isready` health check.
    Both services take a password through `${POSTGRES_PASSWORD}` interpolation.
    Pass `DB_HOST=db` to the app. Do not publish the database port.

    >>> compose_services()['services']['app']['depends_on']['db']['condition']
    'service_healthy'
    """
    raise NotImplementedError
