# Setup guide

Most people need only the four steps below (about 10 minutes). The rest of this page covers optional extras and fixes.

## 1. Install the tools

| Tool | Why | Install |
|---|---|---|
| **uv** | installs Python and all packages, and runs the course | Windows PowerShell: `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 \| iex"` · macOS/Linux: `curl -LsSf https://astral.sh/uv/install.sh \| sh` |
| **Git** | download the course and track your own changes | <https://git-scm.com/downloads> |
| **VS Code** (recommended) | editor | <https://code.visualstudio.com/>, plus the *Python* and *marimo* extensions |

Close and reopen your terminal after installing, then check with `uv --version` and `git --version`.

## 2. Get the course

```bash
git clone <repository-url> PythonClass
cd PythonClass
```

## 3. Install everything

```bash
uv sync
```

This reads `pyproject.toml` and `uv.lock`, downloads Python 3.12 if you don't have it, and creates a private `.venv/`.
You never need to "activate" anything. Always run commands through `uv run …`.

## 4. Check and start

```bash
uv run course doctor     # every core row should be ✔
uv run course start 000.01
```

---

## Optional extras

| For | Install | Notes |
|---|---|---|
| Track 103 (Spark) | `uv sync --inexact --group spark` | also needs Java 17 and Linux/macOS/WSL2. See below |
| Lesson 104.10 (MLflow) | `uv sync --inexact --group ai` | |
| Open lessons in Jupyter (`--jupyter`) | `uv sync --inexact --group jupyter` | marimo is the default editor and needs nothing extra |
| Everything | `uv sync --all-groups` | |

`--inexact` adds a group without removing the others you already installed. A plain `uv sync` resets the environment to the default groups.
| pip users | `pip install -r requirements.txt` | generated from the lock file. uv is still recommended |

### Spark on Windows

Spark on native Windows can read data but cannot write files (it needs Hadoop's `winutils.exe`, which we don't ship). Choose one:

1. **WSL2** (recommended): `wsl --install -d Ubuntu`, then inside Ubuntu: install uv, clone the course, and run
   `uv sync --inexact --group spark` and `sudo apt install openjdk-17-jre-headless`.
2. **Docker Desktop**: `uv run course docker start 103.01`. The first run builds a Linux image with Java (a few minutes).
3. **Databricks Free Edition**: import the lesson files into a free workspace. 103.01 shows how.

### Real LLM provider (track 104, optional)

The AI lessons use an offline mock model by default, which is free and deterministic. To try a real OpenAI-compatible
provider, set all three variables in your terminal session. Never put keys in files you commit.

```powershell
$env:PYCLASS_LLM_BASE_URL = "https://api.openai.com/v1"
$env:PYCLASS_LLM_API_KEY  = "<your key>"
$env:PYCLASS_LLM_MODEL    = "gpt-4o-mini"
```

### PostgreSQL (lesson 102.06, optional)

```bash
docker run -d --name harbor-pg -e POSTGRES_PASSWORD=harbor -p 127.0.0.1:5432:5432 postgres:17   # loopback only
uv pip install "psycopg[binary]"   # the PostgreSQL driver (not installed by default)
# then, in your terminal session:
#   PowerShell: $env:PYCLASS_PG_URL = "postgresql+psycopg://postgres:harbor@localhost:5432/postgres"
```

## Troubleshooting

| Symptom | Fix |
|---|---|
| `uv: command not found` | Reopen the terminal. On Windows, sign out and in again so PATH refreshes |
| PowerShell says scripts are disabled | Use the exact install command above (it includes `-ExecutionPolicy ByPass`) |
| `course doctor` shows ✘ for a group | Run the command in the "How to fix" column |
| A lesson says "needs the spark service" | See "Spark on Windows" above |
| VS Code can't find the interpreter | Command Palette → *Python: Select Interpreter* → `.venv` in this folder |
| Something odd after `git pull` | `uv sync` (dependencies may have changed) |
| I broke my exercise file | `uv run course reset <id>`. Your old file is kept in `workspace/<id>/.bak/` |
| `fatal: detected dubious ownership` when cloning | The folder is owned by another user. Clone into your own user folder, or ask IT |
