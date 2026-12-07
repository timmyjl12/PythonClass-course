"""Tiny static site generator (decision D3): every page is derived from the catalog. No hand-made table of contents."""

from __future__ import annotations

import html
import re
import shutil
from collections.abc import Callable
from pathlib import Path

import markdown as md

from . import catalog as catalog_mod
from . import export
from .catalog import Catalog, Lesson, Track
from .paths import build_root, repo_root

CSS = """
:root{--fg:#1d2433;--muted:#5b6475;--bg:#fbfcfe;--card:#fff;--line:#e3e7ef;--accent:#1f6feb;--ok:#1a7f37}
*{box-sizing:border-box}body{margin:0;font:16px/1.6 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:var(--fg);background:var(--bg)}
header{background:#0d1b2a;color:#fff;padding:14px 24px;display:flex;gap:24px;align-items:center;flex-wrap:wrap}
header a{color:#cfe3ff;text-decoration:none}header .brand{font-weight:700;color:#fff;font-size:18px}
main{max-width:980px;margin:0 auto;padding:24px}a{color:var(--accent)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:16px}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px}
.card h3{margin:.2em 0}.muted{color:var(--muted)}.pill{display:inline-block;font-size:12px;padding:1px 8px;border-radius:99px;background:#eef3fb;color:#2b4a7a;margin-right:4px}
table{border-collapse:collapse;width:100%}td,th{border-bottom:1px solid var(--line);padding:8px;text-align:left;vertical-align:top}
code{background:#f0f2f6;padding:1px 5px;border-radius:4px}pre{background:#0d1b2a;color:#e6edf3;padding:12px;border-radius:8px;overflow:auto}pre code{background:none;color:inherit}
iframe{width:100%;height:80vh;border:1px solid var(--line);border-radius:8px;background:#fff}
nav.pager{display:flex;justify-content:space-between;margin:16px 0}
"""


def _page(title: str, body: str, depth: int, cat: Catalog) -> str:
    up = "../" * depth
    links = " ".join(f'<a href="{up}tracks/{t.id}.html">{t.id}</a>' for t in cat.tracks)
    return (
        f"<!doctype html><html lang=en><head><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'>"
        f"<title>{html.escape(title)} · {html.escape(cat.title)}</title><link rel=stylesheet href='{up}style.css'></head><body>"
        f"<header><a class=brand href='{up}index.html'>{html.escape(cat.title)}</a>{links}"
        f"<a href='{up}how-to.html'>How to use</a><a href='{up}cheatsheet.html'>Cheat sheet</a><a href='{up}data.html'>Data</a></header>"
        f"<main>{body}</main></body></html>"
    )


def _md(text: str) -> str:
    return md.markdown(text, extensions=["tables", "fenced_code"])


def _lesson_card(lesson: Lesson, depth: int) -> str:
    up = "../" * depth
    groups = "".join(f"<span class=pill>{g}</span>" for g in lesson.groups if g != "core")
    graded = (
        "<span class=pill>graded</span>" if lesson.graded else "<span class=pill>reading</span>"
    )
    return (
        f"<div class=card><div class=muted>{lesson.id} · {lesson.minutes} min</div>"
        f"<h3><a href='{up}lessons/{lesson.id}.html'>{html.escape(lesson.title)}</a></h3>"
        f"<div>{html.escape(lesson.summary)}</div><div style='margin-top:8px'>{graded}{groups}</div></div>"
    )


def _index(cat: Catalog) -> str:
    cards = "".join(
        f"<div class=card><div class=muted>Track {t.id} · {len(t.lessons)} lessons · "
        f"{sum(x.minutes for x in t.lessons) // 60} h</div><h3><a href='tracks/{t.id}.html'>{html.escape(t.title)}</a></h3>"
        f"<div>{html.escape(t.summary)}</div></div>"
        for t in cat.tracks
    )
    intro = _md(
        "Every lesson is a **marimo notebook** that you can run, change and explore. Most lessons end with "
        "**graded exercises**: you write the code and the course checks it for you.\n\n"
        "```\nuv sync\nuv run course next\n```\n\nNew here? Read **[How to use this course](how-to.html)**."
    )
    return _page(
        "Home", f"<h1>{html.escape(cat.title)}</h1>{intro}<div class=grid>{cards}</div>", 0, cat
    )


def _track(cat: Catalog, t: Track) -> str:
    cards = (
        "".join(_lesson_card(x, 1) for x in t.lessons) or "<p class=muted>Lessons coming soon.</p>"
    )
    return _page(
        t.title,
        f"<h1>{t.id} · {html.escape(t.title)}</h1><p>{html.escape(t.summary)}</p>"
        f"<div class=grid>{cards}</div>",
        1,
        cat,
    )


def _lesson(cat: Catalog, lesson: Lesson, exported: str | None) -> str:
    lessons = cat.lessons
    i = next(k for k, x in enumerate(lessons) if x.id == lesson.id)
    prev_ = (
        f"<a href='{lessons[i - 1].id}.html'>← {lessons[i - 1].id} {html.escape(lessons[i - 1].title)}</a>"
        if i
        else "<span></span>"
    )
    next_ = (
        f"<a href='{lessons[i + 1].id}.html'>{lessons[i + 1].id} {html.escape(lessons[i + 1].title)} →</a>"
        if i + 1 < len(lessons)
        else "<span></span>"
    )
    objectives = "".join(f"<li>{html.escape(o)}</li>" for o in lesson.objectives)
    practice = (
        f"<pre><code>uv run course start {lesson.id}\nuv run course check {lesson.id}\nuv run course hint {lesson.id}</code></pre>"
        if lesson.graded
        else f"<pre><code>uv run course open {lesson.id}\nuv run course done {lesson.id}</code></pre>"
    )
    frame = (
        f"<iframe src='{exported}' title='{html.escape(lesson.title)}' loading=lazy></iframe>"
        f"<p class=muted><a href='{exported}'>Open the lesson full screen</a></p>"
        if exported
        else "<p class=muted>Lesson preview not exported in this build. Run it locally with the command above.</p>"
    )
    body = (
        f"<nav class=pager>{prev_}{next_}</nav><h1>{lesson.id} · {html.escape(lesson.title)}</h1>"
        f"<p class=muted>About {lesson.minutes} minutes · track <a href='../tracks/{lesson.track}.html'>{lesson.track}</a></p>"
        f"<p>{html.escape(lesson.summary)}</p><h3>You will be able to</h3><ul>{objectives}</ul>"
        f"<h3>Run it yourself</h3>{practice}{frame}<nav class=pager>{prev_}{next_}</nav>"
    )
    return _page(lesson.title, body, 1, cat)


def _from_markdown(cat: Catalog, source: Path, title: str) -> str:
    text = (
        source.read_text(encoding="utf-8")
        if source.exists()
        else f"# {title}\n\n(missing {source.name})"
    )
    return _page(title, _md(text), 0, cat)


def build(
    out: Path | None = None,
    only: list[str] | None = None,
    export_lessons: bool = True,
    log: Callable[[str], object] = print,
) -> Path:
    cat = catalog_mod.load()
    final = (out or build_root() / "site").resolve()
    _check_target(final)
    # Build into a sibling staging folder, then swap. A failed build never destroys the previous site.
    out = final.with_name(final.name + ".building")
    if out.exists():
        shutil.rmtree(out)
    (out / "tracks").mkdir(parents=True)
    (out / MARKER).write_text("built by `course build site`; safe to delete\n", encoding="utf-8")
    (out / "lessons").mkdir()
    (out / "style.css").write_text(CSS, encoding="utf-8")
    (out / "index.html").write_text(_index(cat), encoding="utf-8")
    docs = repo_root() / "docs"
    for name, title in (("how-to", "How to use this course"), ("cheatsheet", "Python cheat sheet")):
        (out / f"{name}.html").write_text(
            _from_markdown(cat, docs / f"{name}.md", title), encoding="utf-8"
        )
    (out / "data.html").write_text(
        _from_markdown(cat, repo_root() / "data" / "README.md", "The Harbor Goods dataset"),
        encoding="utf-8",
    )
    for t in cat.tracks:
        (out / "tracks" / f"{t.id}.html").write_text(_track(cat, t), encoding="utf-8")
    wanted = {catalog_mod.normalise_id(x) for x in only} if only else None
    for lesson in cat.lessons:
        exported = None
        if export_lessons and (wanted is None or lesson.id in wanted):
            try:
                page = export.export_page(lesson, out / "lessons" / "app")
                exported = page.relative_to(out / "lessons").as_posix()
                log(f"✔ exported {lesson.id}")
            except (RuntimeError, OSError) as exc:
                log(f"✘ {lesson.id}: {str(exc)[:500]}")
                raise
        (out / "lessons" / f"{lesson.id}.html").write_text(
            _lesson(cat, lesson, exported), encoding="utf-8"
        )
    if final.exists():
        shutil.rmtree(final)  # safe: _check_target proved it is one of our own builds
    out.rename(final)
    return final


MARKER = ".pyclass-site"


def _check_target(path: Path) -> None:
    """Refuse to overwrite anything that is not empty and not a previous site build."""
    root = repo_root().resolve()
    if path in (root, *root.parents) or path == Path.home().resolve():
        raise ValueError(f"refusing to build the site into {path}")
    if path.exists() and (
        not path.is_dir() or (any(path.iterdir()) and not (path / MARKER).exists())
    ):
        raise ValueError(
            f"{path} already exists and was not created by `course build site`. "
            "Choose an empty or new folder."
        )


HREF = re.compile(r"""(?:href|src)=['"]([^'"#?]+)""")


def broken_links(site: Path) -> list[str]:
    """Internal links that point at missing files (V9 link check)."""
    bad = []
    for page in site.rglob("*.html"):
        if "app" in page.relative_to(site).parts:
            continue  # exported marimo bundles manage their own assets
        for target in HREF.findall(page.read_text(encoding="utf-8")):
            if target.startswith(("http://", "https://", "mailto:", "data:")):
                continue
            if not (page.parent / target).resolve().exists():
                bad.append(f"{page.relative_to(site).as_posix()} -> {target}")
    return bad
