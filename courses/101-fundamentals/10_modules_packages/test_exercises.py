"""Grader for 101.10. Each test is named test_<exercise> or test_<exercise>__<detail>."""

import math
from types import ModuleType

import pytest


def test_module_exists(ex):
    assert ex.module_exists("json") is True
    assert ex.module_exists("definitely_not_a_real_module_xyz") is False


def test_module_exists__edge_cases(ex):
    assert ex.module_exists("") is False, "empty string should return False"
    assert ex.module_exists("no_such_pkg_xyz.sub") is False, (
        "missing parent package should return False, not raise ModuleNotFoundError"
    )


def test_stdlib_or_thirdparty(ex):
    assert ex.stdlib_or_thirdparty("pathlib") == "stdlib"
    assert ex.stdlib_or_thirdparty("pytest") == "third-party"
    assert ex.stdlib_or_thirdparty("no_such_module_xyz") == "missing"


def test_stdlib_or_thirdparty__submodule(ex):
    assert ex.stdlib_or_thirdparty("urllib.parse") == "stdlib"


def test_public_names(ex):
    names = ex.public_names(math)
    assert "sqrt" in names
    assert "pi" in names
    assert names == sorted(names), "names must be sorted A-Z"
    assert not any(n.startswith("_") for n in names), "private/dunder names must be excluded"


def test_public_names__custom_module(ex):
    mod = ModuleType("demo")
    mod.beta = 1  # type: ignore[attr-defined]
    mod.alpha = 2  # type: ignore[attr-defined]
    mod._hidden = 3  # type: ignore[attr-defined]
    assert ex.public_names(mod) == ["alpha", "beta"]


def test_load_module_from_path(ex, tmp_path):
    mod_file = tmp_path / "pricing.py"
    mod_file.write_text(
        "TAX_RATE = 0.08\ndef with_tax(price: float) -> float:\n    return round(price * (1 + TAX_RATE), 2)\n",
        encoding="utf-8",
    )
    mod = ex.load_module_from_path(mod_file)
    assert isinstance(mod, ModuleType)
    assert mod.TAX_RATE == 0.08
    assert mod.with_tax(100.0) == 108.0


def test_load_module_from_path__missing_file(ex, tmp_path):
    with pytest.raises(FileNotFoundError):
        ex.load_module_from_path(tmp_path / "missing.py")
