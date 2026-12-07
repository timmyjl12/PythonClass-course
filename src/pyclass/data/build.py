"""Write a whole dataset size to disk: clean and raw variants, in each requested format."""

from __future__ import annotations

import shutil
import time
from pathlib import Path

import pandas as pd

from ..paths import data_root
from . import writers
from .mess import make_raw
from .schema import DEFAULT_SEED, SIZES, TABLES
from .synth import build_tables, iter_tables

TEXT = {"csv", "jsonl"}


def _norm(fmts: tuple[str, ...]) -> set[str]:
    return {"text" if f in TEXT else f for f in fmts}


FORMATS = {"text", "parquet", "xlsx", "sqlite"}


def size_dir(size: str, seed: int = DEFAULT_SEED, root: Path | None = None) -> Path:
    """data/<size> for the default seed, data/<size>-seed<N> otherwise, so seeds never mix."""
    name = size if seed == DEFAULT_SEED else f"{size}-seed{seed}"
    return (root or data_root()) / name


def _marker(folder: Path, fmt: str) -> Path:
    return folder / f".complete-{fmt}"


def is_present(size: str, variant: str, fmt: str, seed: int = DEFAULT_SEED) -> bool:
    """True only when a format was fully written for this seed (a completion marker exists)."""
    f = "text" if fmt in TEXT else fmt
    if f not in FORMATS:
        raise ValueError(f"Unknown format {fmt!r}")
    m = _marker(size_dir(size, seed) / variant, f)
    return m.exists() and m.read_text(encoding="utf-8").strip() == str(seed)


def generate_size(
    size: str,
    seed: int = DEFAULT_SEED,
    fmts: tuple[str, ...] | None = None,
    out: Path | None = None,
    progress: bool = False,
) -> Path:
    if size not in SIZES:
        raise KeyError(f"Unknown size {size!r}. Choose from: {', '.join(SIZES)}")
    spec = SIZES[size]
    wanted = _norm(fmts or spec.formats)
    if "text" in wanted and not spec.text:
        raise ValueError(f"Size {size!r} is Parquet-only (too big for CSV). Use fmts=('parquet',).")
    root = size_dir(size, seed, out)
    say = (lambda msg: print(msg, flush=True)) if progress else (lambda msg: None)
    t0 = time.perf_counter()

    if size == "large":
        _stream_large(spec, seed, root / "clean", say)
        _mark(root / "clean", {"parquet"}, seed)
    else:
        tables = build_tables(spec, seed)
        say(
            f"generated {size} in {time.perf_counter() - t0:.1f}s: "
            + ", ".join(f"{k}={len(v):,}" for k, v in tables.items())
        )
        _unmark(root / "clean", wanted)
        _write_variant(tables, root / "clean", wanted)
        if spec.raw:
            raw, manifest = make_raw(tables, seed)
            _unmark(root / "raw", wanted)
            _write_variant(raw, root / "raw", wanted)
            manifest.to_csv(root / "raw" / "MESS_MANIFEST.csv", index=False, lineterminator="\n")
        if size == "tiny" and "text" in wanted:
            writers.write_manifest(root)
        # Markers are written last: a crash mid-write leaves the format "missing", never half-valid.
        _mark(root / "clean", wanted, seed)
        if spec.raw:
            _mark(root / "raw", wanted, seed)
    say(f"wrote {root} in {time.perf_counter() - t0:.1f}s")
    return root


def _unmark(folder: Path, fmts: set[str]) -> None:
    for f in fmts:
        _marker(folder, f).unlink(missing_ok=True)


def _mark(folder: Path, fmts: set[str], seed: int) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for f in fmts:
        _marker(folder, f).write_text(str(seed), encoding="utf-8")


def _write_variant(tables: dict[str, pd.DataFrame], folder: Path, wanted: set[str]) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for name in TABLES:
        df = tables[name]
        if "text" in wanted:
            writers.write_text(df, name, folder)
        if "parquet" in wanted:
            writers.write_parquet(_parquet_safe(df), name, folder)
    if "xlsx" in wanted:
        writers.write_xlsx(tables, folder / "harbor_goods.xlsx")
    if "sqlite" in wanted:
        writers.write_sqlite(tables, folder / "harbor_goods.sqlite")


def _parquet_safe(df: pd.DataFrame) -> pd.DataFrame:
    """Raw variants hold mixed types in object columns. Store those columns as strings."""
    out = df.copy()
    for col in out.columns:
        if out[col].dtype == object:
            out[col] = out[col].map(
                lambda v: None if v is None or (isinstance(v, float) and pd.isna(v)) else str(v)
            )
    return out


def _stream_large(spec, seed: int, folder: Path, say) -> None:
    if folder.exists():
        shutil.rmtree(folder)  # only ever our own generated folder: data/<size>[-seedN]/clean
    parts: dict[str, int] = {}
    for name, df in iter_tables(spec, seed):
        n = parts.get(name, 0)
        writers.write_parquet(df, name, folder, part=n)
        parts[name] = n + 1
        say(f"  {name} part {n}: {len(df):,} rows")
