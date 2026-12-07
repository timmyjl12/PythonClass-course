"""Exercises for 104.01 — Project structure & packaging."""


def parse_version(s: str) -> tuple[int, int, int]:
    """Parse a semantic version string ``MAJOR.MINOR.PATCH`` into a 3-tuple of ints.

    Strip leading/trailing whitespace and an optional leading ``"v"``.
    Raise ``ValueError`` unless there are three parts made of ASCII digits.
    This exercise covers numeric versions only, not prerelease or build tags.

    >>> parse_version("2.0.1")
    (2, 0, 1)
    >>> parse_version("v1.4.0")
    (1, 4, 0)
    """
    raise NotImplementedError


def bump(version: str, part: str) -> str:
    """Return ``version`` bumped on ``part`` (``"major"``, ``"minor"``, or ``"patch"``).

    Bumping ``major`` resets minor and patch to 0.
    Bumping ``minor`` resets patch to 0.
    Raise ``ValueError`` for an unknown ``part`` or an invalid ``version``.

    >>> bump("1.2.3", "patch")
    '1.2.4'
    >>> bump("1.2.3", "minor")
    '1.3.0'
    >>> bump("1.2.3", "major")
    '2.0.0'
    """
    raise NotImplementedError


def validate_pyproject(toml_text: str) -> list[str]:
    r"""Check a ``pyproject.toml`` string and return a list of problem messages.

    Return an empty list when valid. Check:
    - valid TOML syntax (if invalid, return a single-item list describing the error)
    - ``[project]`` table exists
    - ``project.name`` is a non-empty string
    - ``project.version`` is a valid semver string (checked with ``parse_version``)
    - ``project.requires-python`` is a non-empty string
    - ``[build-system]`` table exists with a non-empty ``build-backend`` string

    >>> validate_pyproject(
    ...     '[project]\nname = "app"\nversion = "0.1.0"\nrequires-python = ">=3.12"\n'
    ...     '[build-system]\nbuild-backend = "hatchling.build"\n'
    ... )
    []
    """
    raise NotImplementedError


def src_layout_paths(name: str) -> list[str]:
    """Return the starter relative file paths for a ``src/`` layout Python package.

    Strip surrounding whitespace, replace hyphens with underscores, and lowercase.
    Raise ``ValueError`` if the result cannot be used as a Python identifier
    (including an empty name or a Python keyword).

    Must return these 6 POSIX-style paths (forward slashes) in sorted order:
    ``pyproject.toml``, ``README.md``, ``src/<pkg>/__init__.py``,
    ``src/<pkg>/core.py``, ``tests/test_<pkg>.py``, ``LICENSE``.

    >>> src_layout_paths("harbor-tools")
    ['LICENSE', 'README.md', 'pyproject.toml', 'src/harbor_tools/__init__.py', 'src/harbor_tools/core.py', 'tests/test_harbor_tools.py']
    """
    raise NotImplementedError
