"""Tests for the documentation site: its conventions, and that it agrees with the requirements."""

import re
import tomllib
import unicodedata
from pathlib import Path

ROOT = Path(__file__).parent.parent
DOCS = ROOT / "docs-site" / "docs"


def _headings() -> list[tuple[str, str]]:
    """Every level-2 heading of the site, with the page it is on; code blocks left out."""
    found = []
    for page in sorted(DOCS.rglob("*.md")):
        text = re.sub(r"```.*?```", "", page.read_text(encoding="utf-8"), flags=re.S)
        found += [(page.relative_to(DOCS).as_posix(), line[3:]) for line in text.splitlines() if line.startswith("## ")]
    return found


def _emoji(heading: str) -> str:
    """The emoji a heading starts with, with any joined parts and variation selectors."""
    mark = heading.split(" ", 1)[0]
    return mark if mark and unicodedata.category(mark[0]) == "So" else ""


def test_every_level_two_heading_starts_with_its_own_emoji():
    headings = _headings()
    assert headings

    missing = [f"{page}: {text}" for page, text in headings if not _emoji(text)]
    assert missing == [], "no emoji at the start"
    seen: dict[str, str] = {}
    for page, text in headings:
        emoji = _emoji(text)
        assert emoji not in seen, f"{emoji} on {page} is also used on {seen[emoji]}"
        seen[emoji] = page


def test_the_navigation_names_every_page_and_only_pages_that_exist():
    config = tomllib.loads((ROOT / "docs-site" / "zensical.toml").read_text(encoding="utf-8"))

    def pages(entries) -> list[str]:
        out = []
        for entry in entries:
            if isinstance(entry, str):
                out.append(entry)
            else:
                for value in entry.values():
                    out += pages(value) if isinstance(value, list) else [value]
        return out

    named = pages(config["project"]["nav"])
    on_disk = sorted(page.relative_to(DOCS).as_posix() for page in DOCS.rglob("*.md"))
    assert sorted(named) == on_disk


def test_the_data_model_diagram_is_the_one_in_the_requirements():
    def diagram(path: Path) -> str:
        return re.search(r"```mermaid\nerDiagram\n.*?\n```", path.read_text(encoding="utf-8"), re.S).group(0)

    assert diagram(DOCS / "developer" / "data-model.md") == diagram(ROOT / "docs" / "requirements.md")


def test_the_help_fetches_nothing_from_outside():
    """The app serves the site as its help, also offline: no fonts or scripts from a CDN."""
    site = ROOT / "docs-site"
    config = tomllib.loads((site / "zensical.toml").read_text(encoding="utf-8"))["project"]
    assert config["theme"]["font"] is False
    for path in config["extra_javascript"] + config["extra_css"]:
        assert (site / "docs" / path).is_file(), path


def test_every_picture_the_guide_shows_is_there():
    docs = ROOT / "docs-site" / "docs"
    missing = [
        f"{page.relative_to(docs)}: {target}"
        for page in docs.rglob("*.md")
        for target in re.findall(r"!\[[^\]]*\]\(([^)\s]+)", page.read_text(encoding="utf-8"))
        if not (page.parent / target).resolve().is_file()
    ]
    assert not missing, missing


def test_the_home_page_opens_with_the_banner_of_the_readme():
    # The site cannot reach outside its own folder, so it has a copy: a new banner goes to both.
    assert (DOCS / "images" / "banner.png").read_bytes() == (ROOT / "assets" / "banner@2x.png").read_bytes()
    heading, first, *_ = [line for line in (DOCS / "index.md").read_text(encoding="utf-8").splitlines() if line.strip()]
    # The heading is hidden, as the picture holds the title; the picture is what follows it at once.
    assert re.fullmatch(r"# Sleeve & Shelf \{ [^}]*\.home-title\b[^}]*\}", heading), heading
    assert re.fullmatch(r"!\[[^\]]+\]\(images/banner\.png\)\{ [^}]*\.home-banner\b[^}]*\}", first), first
