"""V9 — site builder and generated README (without the slow lesson exports)."""

from __future__ import annotations

from pathlib import Path

from pyclass import catalog, docs, site


def test_site_skeleton_has_every_lesson_and_no_broken_links(tmp_path: Path) -> None:
    out = site.build(out=tmp_path / "site", export_lessons=False, log=lambda _m: None)
    cat = catalog.load()
    for t in cat.tracks:
        page = (out / "tracks" / f"{t.id}.html").read_text(encoding="utf-8")
        positions = [page.find(f"lessons/{x.id}.html") for x in t.lessons]
        assert all(p >= 0 for p in positions), f"track {t.id} page is missing lessons"
        assert positions == sorted(positions), f"track {t.id} lessons are not in catalog order"
    assert len(list((out / "lessons").glob("*.html"))) == len(cat.lessons)
    for name in ("index.html", "how-to.html", "cheatsheet.html", "data.html"):
        assert (out / name).exists()
    assert site.broken_links(out) == []


def test_site_links_to_the_public_repository(tmp_path: Path) -> None:
    out = site.build(out=tmp_path / "site", export_lessons=False, log=lambda _m: None)
    cat = catalog.load()
    assert cat.repo_url.startswith("https://github.com/")
    home = (out / "index.html").read_text(encoding="utf-8")
    assert (
        f"href='{cat.repo_url}'" in home
        and "Get the code" in home
        and f"git clone {cat.repo_url}.git" in home
    )
    lesson = (out / "lessons" / "101.04.html").read_text(encoding="utf-8")
    assert f"{cat.repo_url}/tree/main/courses/101-fundamentals/04_collections" in lesson


def test_readme_generation_is_idempotent() -> None:
    once = docs.render()
    assert "<!-- TRACKS:START" in once and "| Track | Lessons |" in once
    if "<!-- LEGACY:START" in once:  # private repo only
        assert "| Old notebook / file |" in once
    assert docs.render() == once
