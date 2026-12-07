"""Grader for 104.06 — all checks operate on text or dictionaries."""

import json

import pytest


def test_dockerfile(ex):
    text = ex.dockerfile("3.13", "harbor.routes")
    lines = text.splitlines()
    stages = [line for line in lines if line.startswith("FROM ")]
    assert len(stages) == 2 and all("3.13" in line for line in stages), "Use matching Python bases"
    assert any("uv sync" in line and "--locked" in line and "--no-dev" in line for line in lines)
    assert "COPY --from=" in text, "Copy built dependencies into the runtime image"
    assert any(line.startswith("USER ") for line in lines[lines.index(stages[1]) :])
    cmd = json.loads(next(line.removeprefix("CMD ") for line in lines if line.startswith("CMD ")))
    assert cmd[0] == "uvicorn" and "harbor.routes:app" in cmd
    assert "0.0.0.0" in cmd and "8000" in cmd
    assert text.endswith("\n")


@pytest.mark.parametrize(("version", "module"), [("latest", "api"), ("3.12", "bad;name")])
def test_dockerfile__rejects_malformed_input(ex, version, module):
    with pytest.raises(ValueError):
        ex.dockerfile(version, module)


def test_lint_dockerfile__valid(ex):
    text = '# example\n\nfrom python:3.12-slim\nuser 10001:10001\ncmd ["uvicorn", "api:app"]\n'
    assert ex.lint_dockerfile(text) == []


def test_lint_dockerfile__final_stage(ex):
    text = 'FROM python AS build\nUSER 10001\nCMD ["python"]\nFROM python\nUSER 0:app\nCMD python\n'
    assert ex.lint_dockerfile(text) == ["root-user", "exec-cmd"], "Check only the final stage"


def test_lint_dockerfile__missing_and_empty(ex):
    assert ex.lint_dockerfile("# FROM python\n") == ["missing-from"]
    assert ex.lint_dockerfile("FROM python\nUSER app\nCMD []\n") == ["exec-cmd"]


def test_compose_services(ex):
    services = ex.compose_services()["services"]
    app, db = services["app"], services["db"]
    assert app["build"] == "." and app["ports"] == ["8000:8000"]
    assert app["depends_on"]["db"]["condition"] == "service_healthy"
    assert app["environment"]["DB_HOST"] == "db"
    assert app["environment"]["DB_PASSWORD"] == "${POSTGRES_PASSWORD}"
    assert db["image"] == "postgres:16" and db["environment"]["POSTGRES_DB"] == "harbor"
    assert db["environment"]["POSTGRES_PASSWORD"] == "${POSTGRES_PASSWORD}"
    assert "pg_isready" in " ".join(db["healthcheck"]["test"])
    assert not db.get("ports"), "The database should be reachable only on the Compose network"
