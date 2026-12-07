"""101.10 · Modules, imports & packages — exercises.

Work in workspace/101.10/exercises.py (created by `uv run course start 101.10`).
Replace each `raise NotImplementedError` with your code, then run `uv run course check 101.10`.
"""

from pathlib import Path
from types import ModuleType


def module_exists(name: str) -> bool:
    """Return ``True`` if a module named ``name`` can be imported, else ``False``.

    Use ``importlib.util.find_spec`` instead of importing the target. Looking up a dotted
    name can import its parent package. Return ``False`` for empty strings, missing parents,
    or a parent that isn't a package.

    >>> module_exists("json")
    True
    >>> module_exists("definitely_not_a_real_module_xyz")
    False
    """
    raise NotImplementedError


def stdlib_or_thirdparty(name: str) -> str:
    """Classify a module name as ``"stdlib"``, ``"third-party"``, or ``"missing"``.

    Check the top-level name (``name.split('.')[0]``) against ``sys.stdlib_module_names``.
    If it is in the standard library (and exists), return ``"stdlib"``. Otherwise, if it
    can be found via ``importlib.util.find_spec``, return ``"third-party"``. Otherwise
    return ``"missing"``.

    >>> stdlib_or_thirdparty("pathlib")
    'stdlib'
    >>> stdlib_or_thirdparty("pytest")
    'third-party'
    >>> stdlib_or_thirdparty("no_such_module_xyz")
    'missing'
    """
    raise NotImplementedError


def public_names(module: ModuleType) -> list[str]:
    """Return a sorted list of public attribute names on ``module``.

    Public names are those returned by ``dir(module)`` that do NOT start with ``"_"``.

    >>> import math
    >>> "sqrt" in public_names(math)
    True
    >>> any(n.startswith("_") for n in public_names(math))
    False
    """
    raise NotImplementedError


def load_module_from_path(path: Path | str) -> ModuleType:
    """Load and execute a Python ``.py`` file at ``path`` and return the module object.

    Raise ``FileNotFoundError`` if ``path`` does not exist.
    Use ``importlib.util.spec_from_file_location`` and ``module_from_spec``.

    >>> from tempfile import TemporaryDirectory
    >>> with TemporaryDirectory() as folder:
    ...     path = Path(folder) / "helper.py"
    ...     _ = path.write_text('store_id = "S000"', encoding="utf-8")
    ...     load_module_from_path(path).store_id
    'S000'
    """
    raise NotImplementedError
