"""Tests for the help: the documentation site within the app, and its link from every screen."""

import re
import tomllib
import unicodedata
from pathlib import Path

import pytest

from sleeve_shelf.web.app import create_app
from sleeve_shelf.web.help import ONLINE
from sleeve_shelf.web.navigation import PAGE_HELP, SECTIONS

DOCS = Path(__file__).parent.parent / "docs-site" / "docs"


@pytest.fixture
def site(tmp_path):
    site = tmp_path / "site"
    (site / "user" / "shelves").mkdir(parents=True)
    (site / "user" / "index.html").write_text("guide")
    (site / "user" / "shelves" / "index.html").write_text("shelves")
    (site / "assets").mkdir()
    (site / "assets" / "main.css").write_text("css")
    return site


def _client(tmp_path, monkeypatch, site):
    monkeypatch.setenv("SLEEVE_SHELF_HELP_DIR", str(site))
    return create_app(tmp_path / "data").test_client()


def test_the_built_site_is_served_under_help(tmp_path, monkeypatch, site):
    client = _client(tmp_path, monkeypatch, site)

    assert client.get("/help/").headers["Location"] == "/help/user/"
    assert client.get("/help/user/shelves/").data == b"shelves"
    assert client.get("/help/assets/main.css").data == b"css"
    # A page without its slash goes to it, so its relative links work.
    assert client.get("/help/user/shelves").headers["Location"] == "/help/user/shelves/"
    assert client.get("/help/user/nothing/").status_code == 404
    assert client.get("/help/../pyproject.toml").status_code == 404


def test_the_help_follows_the_theme_of_the_app(tmp_path, monkeypatch, site):
    (site / "user" / "index.html").write_text("<head><title>Größe</title></head><body>guide</body>", encoding="utf-8")
    client = _client(tmp_path, monkeypatch, site)

    answer = client.get("/help/user/")

    # In the head, so the theme is there before anything is shown.
    head = answer.text.split("</head>")[0]
    assert "Größe" in head and "/static/help-theme.js" in head and "/static/help-theme.css" in head
    assert client.get("/help/user/", headers={"If-None-Match": answer.headers["ETag"]}).status_code == 304
    assert client.get("/help/user/nothing.html").status_code == 404
    assert client.get("/help/user/../../secret.html").status_code == 404


def test_the_help_and_the_app_agree_on_where_the_theme_is_kept():
    static = DOCS.parent.parent / "src" / "sleeve_shelf" / "web" / "static"
    key = re.search(r'STORAGE_KEY = "([^"]+)"', (static / "theme.js").read_text(encoding="utf-8")).group(1)
    assert f'APP_KEY = "{key}"' in (static / "help-theme.js").read_text(encoding="utf-8")
    # The script names the site's themes by their place in the configuration.
    config = tomllib.loads((DOCS.parent / "zensical.toml").read_text(encoding="utf-8"))
    assert [option.get("scheme") for option in config["project"]["theme"]["palette"]] == [None, "default", "slate"]


def test_without_a_built_site_the_help_comes_from_github_pages(tmp_path, monkeypatch):
    client = _client(tmp_path, monkeypatch, tmp_path / "nowhere")

    assert client.get("/help/user/shelves/").headers["Location"] == ONLINE + "user/shelves/"


def _slug(heading: str) -> str:
    """A heading's anchor as the documentation site makes it: emoji and signs left out."""
    text = unicodedata.normalize("NFKD", heading).encode("ascii", "ignore").decode()
    text = re.sub(r"[^\w\s-]", "", text).strip().lower()
    return re.sub(r"[-\s]+", "-", text)


def test_every_screen_points_to_a_part_of_the_user_guide_that_exists():
    targets = [tab.help for section in SECTIONS for tab in section.tabs]
    targets += [section.help for section in SECTIONS if section.help] + list(PAGE_HELP.values())
    assert all(targets), "a tab without help"

    for target in targets:
        page, _, anchor = target.partition("#")
        # "user/" is user/index.md, "user/browsing/" is user/browsing.md.
        folder = DOCS / page / "index.md"
        source = folder if folder.is_file() else DOCS / (page.rstrip("/") + ".md")
        assert source.is_file(), target
        if anchor:
            text = re.sub(r"```.*?```", "", source.read_text(encoding="utf-8"), flags=re.S)
            anchors = {_slug(line.lstrip("#")) for line in text.splitlines() if line.startswith("#")}
            assert anchor in anchors, f"{target}: no heading with that anchor"


def _anchors(page: Path) -> set[str]:
    text = re.sub(r"^ *```.*?^ *```", "", page.read_text(encoding="utf-8"), flags=re.S | re.M)
    anchors = set()
    for line in text.splitlines():
        if line.startswith("#"):
            # A heading with an id of its own ({#d4}) is reached by that id, not by its words.
            own = re.search(r"\{#([\w-]+)\}\s*$", line)
            anchors.add(own.group(1) if own else _slug(line.lstrip("#")))
    return anchors


def test_every_link_between_the_pages_leads_to_a_heading_that_exists():
    # The build does not check the part behind the #: a heading that moves would leave its links behind.
    broken, checked = [], 0
    for page in DOCS.rglob("*.md"):
        for target in re.findall(r"\]\(([^)\s:]+)\)", page.read_text(encoding="utf-8")):
            path, _, anchor = target.partition("#")
            to = (page.parent / path).resolve() if path else page
            if to.suffix != ".md":
                continue
            checked += 1
            if not to.is_file() or (anchor and anchor not in _anchors(to)):
                broken.append(f"{page.relative_to(DOCS)}: {target}")
    assert checked
    assert broken == []


def test_every_screen_links_to_its_part_of_the_guide(tmp_path, monkeypatch, site):
    from openpyxl import Workbook

    client = _client(tmp_path, monkeypatch, site)
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Kastindeling"
    sheet.append(["Locatie", "Vak", "Cluster", "Era-band (artiest)", "Artiest", "Titel"])
    sheet.append(["Kast", "a", "Jazz", "voor 1960", "Miles Davis", "Kind Of Blue"])
    path = tmp_path / "layout.xlsx"
    workbook.save(path)
    with path.open("rb") as file:
        client.post("/setup/upload", data={"workbook": (file, "layout.xlsx")})
    client.post("/setup/confirm")

    assert 'class="ss-help-link" href="/help/user/shelves/#layout"' in client.get("/layout/").text
    assert 'href="/help/user/albums-and-artists/#an-artists-page"' in client.get("/artists/1").text
    assert 'href="/help/user/settings/#settings"' in client.get("/settings/").text
    assert 'class="ss-help-link" href="/help/user/worklist/#the-dashboard"' in client.get("/dashboard/").text
    assert 'class="ss-help-link" href="/help/user/widths/#measure-your-shelves"' in client.get("/storage/measure").text
    assert 'href="/help/user/" class="ss-nav-help" target="sleeve-shelf-help"' in client.get("/dashboard/").text


def _build_help():
    """docs-site/build_help.py as a module."""
    import importlib.util

    path = DOCS.parent / "build_help.py"
    spec = importlib.util.spec_from_file_location("build_help", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_images_help_is_the_user_guide_alone_with_its_version(tmp_path):
    help_dir = tmp_path / "help"
    _build_help().build(help_dir, version="0.12.0+test.1", strict=True)

    assert (help_dir / "user" / "shelves" / "index.html").is_file()
    assert not (help_dir / "developer").exists()
    assert not (help_dir / "project").exists()
    page = (help_dir / "user" / "shelves" / "index.html").read_text(encoding="utf-8")
    assert "Sleeve &amp; Shelf · version 0.12.0+test.1" in page
    assert "Data provided by Discogs.</a>" in page and "not affiliated with" in page
    assert "md-tabs" not in page
    assert _build_help().outside_resources(help_dir) == []


def test_the_image_builds_its_help_with_its_version():
    dockerfile = (DOCS.parent.parent / "docker" / "Dockerfile").read_text(encoding="utf-8")
    assert 'python build_help.py --strict --version "${APP_VERSION}" /app/help' in dockerfile
    assert "COPY --from=docs /app/help /app/help" in dockerfile
