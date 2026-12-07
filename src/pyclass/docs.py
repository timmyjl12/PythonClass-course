"""Regenerate the catalog-derived sections of README.md (tracks table and the legacy → lesson map).

uv run python -m pyclass.docs          # rewrite README.md in place
uv run python -m pyclass.docs --check  # exit 1 if README.md is stale (used in CI)
"""

from __future__ import annotations

import re
import sys
from collections import defaultdict

from . import catalog as catalog_mod
from .paths import repo_root


def tracks_table(cat: catalog_mod.Catalog) -> str:
    rows = ["| Track | Lessons | Hours | What you will be able to do |", "|---|---:|---:|---|"]
    for t in cat.tracks:
        hours = sum(x.minutes for x in t.lessons) / 60
        rows.append(f"| **{t.id} · {t.title}** | {len(t.lessons)} | {hours:.0f} | {t.summary} |")
    return "\n".join(rows)


def legacy_table(cat: catalog_mod.Catalog) -> str:
    where: dict[str, list[str]] = defaultdict(list)
    for lesson in cat.lessons:
        for src in lesson.legacy:
            file = src.split("#", 1)[0]
            label = f"{lesson.id} {lesson.title}"
            if label not in where[file]:
                where[file].append(label)
    rows = ["| Old notebook / file | Now taught in |", "|---|---|"]
    for file in sorted(where):
        rows.append(f"| `{file}` | {'; '.join(where[file])} |")
    return "\n".join(rows)


def _replace(text: str, tag: str, body: str) -> str:
    pattern = re.compile(rf"(<!-- {tag}:START[^>]*-->\n).*?(<!-- {tag}:END -->)", re.S)
    if not pattern.search(text):
        raise ValueError(f"README is missing the {tag} markers")
    return pattern.sub(lambda m: m.group(1) + body + "\n" + m.group(2), text)


def render() -> str:
    cat = catalog_mod.load()
    readme = (repo_root() / "README.md").read_text(encoding="utf-8")
    readme = _replace(readme, "TRACKS", tracks_table(cat))
    if "<!-- LEGACY:START" in readme:  # optional: absent in the public snapshot
        readme = _replace(readme, "LEGACY", legacy_table(cat))
    return readme


def main(argv: list[str]) -> int:
    path = repo_root() / "README.md"
    new = render()
    if "--check" in argv:
        stale = path.read_text(encoding="utf-8") != new
        print(
            "README.md is stale. Run `uv run python -m pyclass.docs`"
            if stale
            else "README.md up to date"
        )
        return int(stale)
    path.write_text(new, encoding="utf-8", newline="\n")
    print("README.md updated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
