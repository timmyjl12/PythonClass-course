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
    L.header("104.01")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## From notebook to installable package

    Scripts and notebooks are great for exploration, but production code needs a repeatable
    layout so anyone (and CI) can install, test, and run it the same way.

    This course itself is a real Python package called `pyclass`. Look at its layout:

    ```
    pyproject.toml          # single source of truth for metadata, deps, tools
    uv.lock                 # exact pinned dependency versions
    README.md               # how to install and run
    src/pyclass/            # the importable package (src layout)
        __init__.py
        cli.py
    tests/                  # pytest suite
    ```
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Why the `src/` layout?

    In a **flat layout** (`pyclass/` right next to `pyproject.toml`), Python puts the current
    working directory on `sys.path`. That means `pytest` can accidentally import your local
    source files instead of the installed package—hiding missing files or broken packaging.

    Putting the package inside `src/` forces tests to import the **installed** copy.
    """)
    return


@app.cell
def _():
    def make_layout(package_name: str) -> list[str]:
        mod = package_name.strip().lower().replace("-", "_")
        return [
            "pyproject.toml",
            "README.md",
            f"src/{mod}/__init__.py",
            f"tests/test_{mod}.py",
        ]

    print("\n".join(make_layout("harbor-analytics")))
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## `pyproject.toml` (PEP 621)

    `pyproject.toml` is a project configuration file. PEP 621 standardizes the metadata in
    its `[project]` table. Python includes `tomllib` to read TOML.

    Key sections:
    - `[build-system]`: which build backend turns your code into a wheel (e.g. `hatchling`).
    - `[project]`: name, version, `requires-python`, `dependencies`, `license`.
    - `[project.scripts]`: CLI entry points (for example `course = "pyclass.cli:app"`).
    - `[dependency-groups]`: optional dev/test/data groups managed by `uv`.
    """)
    return


@app.cell
def _():
    import tomllib

    from pyclass.paths import repo_root

    with (repo_root() / "pyproject.toml").open("rb") as _file:
        project_config = tomllib.load(_file)
    _project = project_config["project"]
    print("Package:", _project["name"], _project["version"])
    print("Python:", _project["requires-python"])
    print("CLI entry points:", _project["scripts"])
    print("Build backend:", project_config["build-system"]["build-backend"])
    return (project_config,)


@app.cell
def _(mo):
    mo.md(r"""
    ## Turn a callable into a command

    An **entry point** tells the installer what to call when you type a command.
    `course = "pyclass.cli:app"` means import `pyclass.cli` and call its `app` object.
    You can inspect the target without launching the CLI.
    """)
    return


@app.cell
def _(project_config):
    from importlib import import_module

    _module_name, _attr = project_config["project"]["scripts"]["course"].split(":")
    print(
        "Module:", _module_name, "callable:", callable(getattr(import_module(_module_name), _attr))
    )
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Semantic Versioning (SemVer)

    The numeric core of a **semantic version** is `MAJOR.MINOR.PATCH`. The numbers tell
    callers what changed in your public interface. Leave prerelease and build tags aside here.

    - **MAJOR** (`2.0.0`): breaking change that callers must adapt to.
    - **MINOR** (`1.5.0`): new backwards-compatible feature.
    - **PATCH** (`1.4.3`): backwards-compatible bug fix.

    Pick a bump type below to see how `1.4.2` changes.
    """)
    return


@app.cell
def _(mo):
    bump_part = mo.ui.dropdown(
        options=["patch", "minor", "major"], value="minor", label="Bump part"
    )
    bump_part
    return (bump_part,)


@app.cell
def _(bump_part, mo):
    _major, _minor, _patch = 1, 4, 2
    if bump_part.value == "major":
        _next = f"{_major + 1}.0.0"
    elif bump_part.value == "minor":
        _next = f"{_major}.{_minor + 1}.0"
    else:
        _next = f"{_major}.{_minor}.{_patch + 1}"
    mo.md(f"`1.4.2` + **{bump_part.value}** bump → `{_next}`")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Building, docs, and licences

    `uv build` creates two *distributions* under `dist/`: a wheel (`.whl`) ready to install
    and a source archive (`.tar.gz`, or sdist) from which a wheel can be built. The notebook
    only shows the command, since a real build may download tools and write files.

    Every production repo also ships three small text files at the root:
    - `README.md`: what the project does, how to install it, and a 5-line quickstart.
    - `CHANGELOG.md`: human-readable notes per version (Added / Changed / Fixed).
    - `LICENSE`: legal terms (MIT or Apache-2.0 are standard permissive licences).
    """)
    return


@app.cell
def _():
    print("Command: uv build")
    print("Example wheel: dist/harbor_tools-1.4.2-py3-none-any.whl")
    print("Example source archive: dist/harbor_tools-1.4.2.tar.gz")
    return


@app.cell
def _(L):
    L.callout(
        "Tip",
        "Keep `uv.lock` committed for applications and courses so every machine installs the exact "
        "same dependency tree. Libraries usually commit `pyproject.toml` with broad lower bounds.",
    )
    return


@app.cell
def _(L):
    q1 = L.quiz(
        "Why does the `src/` layout catch packaging bugs earlier than a flat layout?",
        [
            "It makes Python run faster at runtime",
            "It prevents tests from accidentally importing the un-installed local folder",
            "It is required by pip to install any package",
        ],
        answer="It prevents tests from accidentally importing the un-installed local folder",
        why="With `src/`, Python does not find your package on the repo root `sys.path`, so tests must import the installed copy.",
    )
    q1.ui
    return (q1,)


@app.cell
def _(q1):
    q1.feedback()
    return


@app.cell
def _(L):
    L.mistakes(
        [
            (
                "Using hyphens in Python module folder names (`src/harbor-tools/`)",
                "Distribution names use hyphens (`harbor-tools`), but importable folders must use underscores (`src/harbor_tools/`).",
            ),
            (
                "Pinning exact `==` versions in `pyproject.toml` for a library",
                "Use lower bounds like `pydantic>=2.9` in `pyproject.toml` and let `uv.lock` hold the exact pins.",
            ),
            (
                "Forgetting to reset minor/patch to 0 on a major bump",
                "Bumping `1.4.2` by `major` gives `2.0.0`, not `2.4.2`.",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("104.01")
    return


if __name__ == "__main__":
    app.run()
