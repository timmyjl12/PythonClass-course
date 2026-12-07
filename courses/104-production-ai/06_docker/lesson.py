import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo

    from pyclass import data
    from pyclass import lesson as L

    return L, data, mo


@app.cell
def _(L):
    L.header("104.06")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Image versus container

    An **image** is a packaged filesystem and its startup settings. A **container** is an
    instance of that image with its own writable layer. You can run two containers from the
    same image without sharing that layer. A **Dockerfile** is the recipe for building it.

    The build and run commands below are text only. To try them yourself, run them from
    your FastAPI project folder containing a Dockerfile. The first command tags an image;
    the second starts a container, maps port 8000, and removes the container when it exits.
    The image stays available. This cell only runs `docker version` to check the CLI and
    daemon when Docker is installed and the notebook is not running headless or in CI.
    """)
    return


@app.cell
def _(L, mo):
    import subprocess

    _reason = L.requires("docker")
    _commands = mo.md(r"""
    ```powershell
    docker build -t harbor-api:0.1.0 .
    docker run --rm -p 127.0.0.1:8000:8000 harbor-api:0.1.0
    ```
    """)
    if _reason:
        _status = L.skipped(_reason)
    elif L.is_ci():
        _status = L.skipped("Live `docker version` check disabled in CI or headless mode.")
    else:
        try:
            _proc = subprocess.run(
                ["docker", "version"], capture_output=True, text=True, timeout=10
            )
            if _proc.returncode == 0:
                _status = mo.plain_text(_proc.stdout)
            else:
                _status = L.skipped("`docker version` could not reach a working Docker daemon.")
        except (OSError, subprocess.TimeoutExpired) as _exc:
            _status = L.skipped(f"`docker version` did not complete: {_exc}")
    mo.vstack([_commands, _status])
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Case study: the course image

    `docker/Dockerfile` starts with a uv image, adds Java for Spark, and installs dependencies
    from `uv.lock`. Its `CMD` runs the course CLI, not a web server. Notice that it copies the
    metadata before `uv sync --locked`: changing source code need not invalidate a layer
    that depends only on metadata. A **layer** is a saved filesystem change Docker can reuse.
    """)
    return


@app.cell
def _():
    from pyclass.paths import repo_root

    _text = (repo_root() / "docker" / "Dockerfile").read_text(encoding="utf-8")
    for _line in _text.splitlines():
        if _line.startswith(("FROM ", "COPY ", "CMD ")) or "uv sync --locked" in _line:
            print(_line.strip())
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Build in one stage, serve in another

    A **stage** starts at each `FROM`. The build stage uses uv to install a locked, packaged
    FastAPI project with `fastapi` and `uvicorn` as runtime dependencies. The runtime stage
    copies only the virtual environment. Use the same Python base and environment path in
    both stages; installed command scripts can refer to that path. `--no-editable` installs
    a copy of your package, so it need not import source left behind in the build stage.

    `USER` selects an unprivileged user. A JSON-array `CMD` launches Uvicorn without an
    extra shell. Listen on `0.0.0.0` inside the container so published ports work. `EXPOSE`
    documents the port but does not publish it. Pick a Python version to inspect the recipe.
    """)
    return


@app.cell
def _(mo):
    python_version = mo.ui.dropdown(["3.12", "3.13"], value="3.12", label="Python base")
    python_version
    return (python_version,)


@app.cell
def _(mo, python_version):
    _base = f"python:{python_version.value}-slim-bookworm"
    mo.md(f"""
    ```dockerfile
    FROM {_base} AS build
    COPY --from=ghcr.io/astral-sh/uv:0.9.0 /uv /usr/local/bin/uv
    WORKDIR /app
    ENV UV_LINK_MODE=copy
    COPY pyproject.toml uv.lock ./
    RUN uv sync --locked --no-dev --no-install-project
    COPY . .
    RUN uv sync --locked --no-dev --no-editable

    FROM {_base} AS runtime
    WORKDIR /app
    COPY --from=build /app/.venv /app/.venv
    ENV PATH="/app/.venv/bin:$PATH"
    USER 10001:10001
    EXPOSE 8000
    CMD ["uvicorn", "harbor.api:app", "--host", "0.0.0.0", "--port", "8000"]
    ```
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Keep the build context small

    The **build context** is the set of files Docker can read during a build. Put
    `.dockerignore` at its root, next to `pyproject.toml` in this example. Exclude the
    local virtual environment and secret files. Keep the lockfile and the sources you want
    packaged. A `.venv` copied from Windows would not work in a Linux image.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ```text
    .venv/
    .git/
    .env
    **/__pycache__/
    .pytest_cache/
    dist/
    ```
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Compose an app and a database

    **Compose** describes related containers, their network, and startup dependencies in one
    YAML file. Containers on that network can use the service name `db` as a hostname. A
    **health check** probes whether a service responds, not just whether its process started.
    `pg_isready` checks if Postgres accepts connections. `service_healthy` makes Compose wait
    before starting the app; the app still needs to handle later outages. For FastAPI, prefer
    a small `/health` route that checks readiness. An `/openapi.json` probe only checks HTTP.

    This wiring is for a future database-backed API. The previous lesson reads tiny tables
    directly and does not use these settings. The password placeholder refers to an environment
    variable; never replace it with a real value in the file.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ```yaml
    services:
      app:
        build: .
        ports: ['127.0.0.1:8000:8000']
        environment:
          DB_HOST: db
          DB_PASSWORD: ${POSTGRES_PASSWORD}
        depends_on:
          db:
            condition: service_healthy
      db:
        image: postgres:16
        environment:
          POSTGRES_DB: harbor
          POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
        healthcheck:
          test: ['CMD', 'pg_isready', '-U', 'postgres', '-d', 'harbor']
          interval: 5s
          timeout: 3s
          retries: 5
    ```
    """)
    return


@app.cell
def _(L):
    L.mistakes(
        [
            (
                "Copying your host's .venv into the image",
                "Build a fresh one inside the image and exclude the local one.",
            ),
            (
                "Calling Postgres at localhost from the app",
                "localhost is the app container. Use the Compose service name db.",
            ),
            (
                "Treating started as healthy",
                "Check readiness and handle failures even after startup.",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("104.06")
    return


if __name__ == "__main__":
    app.run()
