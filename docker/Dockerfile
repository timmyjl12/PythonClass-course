# Linux runtime for lessons that need it (103 Spark on Windows hosts, CI parity).
#   docker build -t pyclass -f docker/Dockerfile .
#   docker run --rm -it -v "$PWD:/course" pyclass uv run course verify --track 103
FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends openjdk-17-jre-headless git procps \
    && rm -rf /var/lib/apt/lists/*

ENV JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64 \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    UV_LINK_MODE=copy \
    PYCLASS_ROOT=/course

WORKDIR /course
COPY pyproject.toml uv.lock README.md ./
RUN mkdir -p src/pyclass && touch src/pyclass/__init__.py \
    && uv sync --locked --group spark --group ai --group jupyter --no-install-project

CMD ["uv", "run", "course"]
