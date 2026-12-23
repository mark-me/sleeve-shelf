"""Tests for the documentation site and its conventions."""

import re
import tomllib
import unicodedata
from pathlib import Path

import pytest

from sleeve_shelf.persistence import store
from sleeve_shelf.web import navigation
from sleeve_shelf.web.app import create_app

ROOT = Path(__file__).parent.parent
DOCS = ROOT / "docs-site" / "docs"


def _headings() -> list[tuple[str, str]]:
    """Every level-2 heading of the guides, with the page it is on; code blocks left out.

    The project pages (roadmap, designs, decisions) follow the playbook's headings, without emoji; the
    changelog marks its releases and kinds of change with emoji of its own.
    """
    found = []
    for page in sorted(DOCS.rglob("*.md")):
        if page.relative_to(DOCS).parts[0] == "project":
            continue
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




def test_every_page_in_the_navigation_has_an_icon_of_the_lucide_set():
    # The icons come with the theme, so the help needs nothing from outside for them.
    import zensical

    lucide = Path(zensical.__file__).parent / "templates" / ".icons" / "lucide"
    problems = []
    for page in sorted(DOCS.rglob("*.md")):
        name = page.relative_to(DOCS).as_posix()
        # The home page is the "Home" tab, not in the navigation on the left.
        if name == "index.md":
            continue
        found = re.match(r"---\nicon: lucide/([a-z0-9-]+)\n---\n", page.read_text(encoding="utf-8"))
        if not found:
            problems.append(f"{name}: no icon")
        elif not (lucide / f"{found[1]}.svg").exists():
            problems.append(f"{name}: no Lucide icon {found[1]}")
    assert problems == []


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
        if not (page.parent / target.partition("#")[0]).resolve().is_file()
    ]
    assert not missing, missing


def test_every_screenshot_is_shown_in_the_theme_the_guide_is_read_in():
    shown = 0
    for page in DOCS.rglob("*.md"):
        found = re.findall(r"!\[([^\]]*)\]\((\S*images/screens/\S+)\)(\{[^}]*\})?", page.read_text(encoding="utf-8"))
        light = [picture for picture in found if picture[1].endswith(".png#only-light")]
        dark = [(alt, path.replace(".png#only-light", "-dark.png#only-dark"), size) for alt, path, size in light]
        assert sorted(found) == sorted(light + dark), page.name
        shown += len(light)
    assert shown


def test_the_home_page_opens_with_the_banner_of_the_readme():
    # The site cannot reach outside its own folder, so it has a copy: a new banner goes to both.
    assert (DOCS / "images" / "banner.png").read_bytes() == (ROOT / "assets" / "banner@2x.png").read_bytes()
    heading, first, *_ = [line for line in (DOCS / "index.md").read_text(encoding="utf-8").splitlines() if line.strip()]
    # The heading is hidden, as the picture holds the title; the picture is what follows it at once.
    assert re.fullmatch(r"# Sleeve & Shelf \{ [^}]*\.home-title\b[^}]*\}", heading), heading
    assert re.fullmatch(r"!\[[^\]]+\]\(images/banner\.png\)\{ [^}]*\.home-banner\b[^}]*\}", first), first


# What is added to the app is described: these are what fell behind before (2026-11-28).


def test_the_guide_lists_every_section_of_the_menu_with_its_tabs(tmp_path):
    text = (DOCS / "user" / "index.md").read_text(encoding="utf-8")
    listed = {
        name: screens.split(" · ")
        for name, screens in re.findall(r"^\| \*\*([^*|]+)\*\* \| ([^|]+?) \|", text, re.M)
    }

    with create_app(tmp_path).test_request_context(headers={"Accept-Language": "en"}):
        menu = {str(section.label): [str(tab.label) for tab in section.tabs] for section in navigation.SECTIONS}

    assert listed == menu


def _variables(path: Path) -> set[str]:
    return set(re.findall(r"SLEEVE_SHELF_[A-Z_]+", path.read_text(encoding="utf-8")))


def test_every_environment_variable_is_described():
    used = set()
    for path in [*(ROOT / "src").rglob("*.py"), *(ROOT / "docker").glob("*.yml"), ROOT / "docker" / "Dockerfile"]:
        used |= _variables(path)
    # What the image sets for itself is for who builds it, not for who runs the app.
    image = {"SLEEVE_SHELF_VERSION", "SLEEVE_SHELF_HELP_DIR"}

    assert used > image
    for page in (DOCS / "user" / "getting-started.md", ROOT / "README.md"):
        assert used - image - _variables(page) == set(), page
    assert image - _variables(DOCS / "developer" / "deployment.md") == set()


def test_the_data_model_page_lists_every_file_the_store_keeps():
    text = (DOCS / "developer" / "data-model.md").read_text(encoding="utf-8")
    table = text.split("## 💾 Files on disk")[1].split("\n## ")[0]
    files = [t.filename for t in store._TABLES.values()]
    assert files
    assert [name for name in files if f"`{name}`" not in table] == []


def _modules(package: str) -> set[str]:
    return {m.stem for m in (ROOT / "src" / "sleeve_shelf" / package).glob("*.py")} - {"__init__"}


@pytest.mark.parametrize("package", ["ingestion", "library", "shelving", "fetching", "insights"])
def test_the_architecture_names_every_module(package):
    text = (DOCS / "developer" / "architecture.md").read_text(encoding="utf-8")
    row = next(line for line in text.splitlines() if line.startswith(f"| `src/sleeve_shelf/{package}/`"))
    assert sorted(m for m in _modules(package) if f"`{m}`" not in row) == []


@pytest.mark.parametrize("package", ["domain", "sorting", "persistence"])
def test_the_reference_holds_every_module(package):
    text = (DOCS / "developer" / "reference" / f"{package}.md").read_text(encoding="utf-8")
    shown = set(re.findall(rf"^::: sleeve_shelf\.{package}\.(\w+)$", text, re.M))
    assert sorted(_modules(package) - shown) == []


def _docker_runs(text: str) -> list[str]:
    """Every docker run command in a text, its continued lines joined, however far it is indented."""
    lines = re.sub(r"\\\n\s*", " ", text).splitlines()
    return [line[line.index("docker run") :] for line in lines if "docker run" in line]


def _open_to_the_network(command: str) -> list[str]:
    ports = re.findall(r"(?<=\s)(?:-p|--publish)(?:\s+|=)?[\"']?([\w.:\[\]/-]+)", command)
    return [port for port in ports if not port.startswith("127.0.0.1:")]


@pytest.mark.parametrize(
    "text",
    [
        "docker run -p 5000:5000 image",
        "    docker run -d \\\n      -p 5000:5000 image",
        "   (umask 077; docker run --publish=0.0.0.0:5000:5000 image)",
        "docker run -p5000:5000 image",
        "docker run -p 127.0.0.1:5000:5000 -p 8080:5000 image",
    ],
)
def test_an_unsafe_docker_command_is_found(text):
    assert [c for c in _docker_runs(text) if _open_to_the_network(c)]


def test_docker_commands_keep_the_app_to_the_machine():
    # Docker opens a published port past the firewall, and without a password anyone may do all.
    pages = [*DOCS.rglob("*.md"), ROOT / "README.md"]
    commands = [c for p in pages for c in _docker_runs(p.read_text(encoding="utf-8"))]
    assert any("5077" in c for c in commands), "a command in an indented block"
    assert [c for c in commands if _open_to_the_network(c)] == []


def test_the_newest_release_has_its_data_for_the_upgrade_test():
    changelog = (DOCS / "project" / "changelog.md").read_text(encoding="utf-8")
    release = re.search(r"^## 📦 (v[\d.]+) ", changelog, re.MULTILINE).group(1)

    made = ROOT / "tests" / "upgrade" / release / "expected.json"

    assert made.exists(), f"make it: uv run python tests/upgrade/make_data.py {release} HEAD"
