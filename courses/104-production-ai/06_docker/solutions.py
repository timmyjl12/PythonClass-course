"""Reference solutions for 104.06 — Docker."""

import json
import keyword
import re
from textwrap import dedent

_HEALTHCHECK = (
    "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/openapi.json', timeout=2)"
)


def dockerfile(python_version: str, app_module: str) -> str:
    """Generate text for a two-stage Dockerfile; do not run Docker."""
    if not re.fullmatch(r"[0-9]+\.[0-9]+", python_version):
        raise ValueError("Use a Python version such as '3.12'")
    if not all(
        part.isidentifier() and not keyword.iskeyword(part) for part in app_module.split(".")
    ):
        raise ValueError("Use a module name such as 'harbor.api'")
    base = f"python:{python_version}-slim-bookworm"
    cmd = json.dumps(["uvicorn", f"{app_module}:app", "--host", "0.0.0.0", "--port", "8000"])
    check = json.dumps(["python", "-c", _HEALTHCHECK])
    return dedent(f"""\
        FROM {base} AS build
        COPY --from=ghcr.io/astral-sh/uv:0.9.0 /uv /usr/local/bin/uv
        WORKDIR /app
        ENV UV_LINK_MODE=copy PATH="/app/.venv/bin:$PATH"
        COPY pyproject.toml uv.lock ./
        RUN uv sync --locked --no-dev --no-install-project
        COPY . .
        RUN uv sync --locked --no-dev --no-editable

        FROM {base} AS runtime
        WORKDIR /app
        COPY --from=build /app/.venv /app/.venv
        ENV PATH="/app/.venv/bin:$PATH"
        USER 10001:10001
        EXPOSE 8000
        HEALTHCHECK --interval=30s --timeout=3s CMD {check}
        CMD {cmd}
        """)


def lint_dockerfile(text: str) -> list[str]:
    """Check the final stage for a non-root USER and exec-form CMD."""
    instructions = []
    for line in text.splitlines():
        if line.strip() and not line.lstrip().startswith("#"):
            name, *args = line.split(maxsplit=1)
            instructions.append((name.upper(), args[0] if args else ""))
    stages = [i for i, (name, _) in enumerate(instructions) if name == "FROM"]
    if not stages:
        return ["missing-from"]

    # The last instruction with a given name is the one the final stage uses.
    final = dict(instructions[stages[-1] + 1 :])
    user = final.get("USER", "").split(":", 1)[0].strip()
    problems = []
    if not user or user == "root" or re.fullmatch(r"0+", user):
        problems.append("root-user")
    try:
        cmd = json.loads(final.get("CMD", ""))
    except json.JSONDecodeError:
        cmd = None
    if not isinstance(cmd, list) or not cmd or not all(isinstance(arg, str) for arg in cmd):
        problems.append("exec-cmd")
    return problems


def compose_services() -> dict:
    """Describe an app and a private Postgres service in Compose."""
    return {
        "services": {
            "app": {
                "build": ".",
                "ports": ["8000:8000"],
                "depends_on": {"db": {"condition": "service_healthy"}},
                "environment": {
                    "DB_HOST": "db",
                    "DB_NAME": "harbor",
                    "DB_USER": "postgres",
                    "DB_PASSWORD": "${POSTGRES_PASSWORD}",
                },
            },
            "db": {
                "image": "postgres:16",
                "environment": {
                    "POSTGRES_DB": "harbor",
                    "POSTGRES_PASSWORD": "${POSTGRES_PASSWORD}",
                },
                "healthcheck": {
                    "test": ["CMD", "pg_isready", "-U", "postgres", "-d", "harbor"],
                    "interval": "5s",
                    "timeout": "3s",
                    "retries": 5,
                },
            },
        }
    }
