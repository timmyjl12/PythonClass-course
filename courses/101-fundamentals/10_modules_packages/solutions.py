"""101.10 · Modules, imports & packages — reference solutions."""

import importlib.util
import sys
from pathlib import Path
from types import ModuleType


def module_exists(name: str) -> bool:
    if not name:
        return False
    try:
        return importlib.util.find_spec(name) is not None
    except (ModuleNotFoundError, ValueError):
        return False


def stdlib_or_thirdparty(name: str) -> str:
    if not module_exists(name):
        return "missing"
    top_level = name.split(".")[0]
    if top_level in sys.stdlib_module_names:
        return "stdlib"
    return "third-party"


def public_names(module: ModuleType) -> list[str]:
    return sorted(n for n in dir(module) if not n.startswith("_"))


def load_module_from_path(path: Path | str) -> ModuleType:
    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"No module file at {file_path}")
    spec = importlib.util.spec_from_file_location(file_path.stem, file_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load module from {file_path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod
