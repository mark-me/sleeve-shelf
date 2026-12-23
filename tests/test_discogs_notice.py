"""Tests for the texts the Discogs API terms ask for: the notice and the attribution."""

import html
import tomllib
from pathlib import Path

import pytest
from flask import url_for
from openpyxl import Workbook

from sleeve_shelf.access import set_password
from sleeve_shelf.web.app import create_app
from sleeve_shelf.web.navigation import SECTIONS, VISITOR_TABS

ROOT = Path(__file__).parent.parent
NOTICE = (
    "This application uses Discogs' API but is not affiliated with, sponsored or endorsed by Discogs. "
    "'Discogs' is a trademark of Zink Media, LLC."
)
ATTRIBUTION = 'href="https://www.discogs.com/"'
WORDS = "Data provided by Discogs.</a>"


@pytest.fixture
def app(tmp_path):
    app = create_app(tmp_path / "data")
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Kastindeling"
    sheet.append(["Locatie", "Vak", "Cluster", "Era-band (artiest)", "Artiest", "Titel"])
    sheet.append(["Kast", "a", "Jazz", "voor 1960", "Miles Davis", "Kind Of Blue"])
    path = tmp_path / "layout.xlsx"
    workbook.save(path)
    client = app.test_client()
    with path.open("rb") as file:
        client.post("/setup/upload", data={"workbook": (file, "layout.xlsx")})
    client.post("/setup/confirm")
    return app


def _shows_both(page: str) -> bool:
    text = html.unescape(page)
    return NOTICE in text and ATTRIBUTION in text and WORDS in text


def test_every_screen_has_the_notice_and_the_attribution_in_either_language(app):
    with app.test_request_context():
        screens = [url_for(tab.endpoint) for section in SECTIONS for tab in section.tabs]
    for language in ("en", "nl"):
        for address in [*screens, "/albums/1", "/artists/1"]:
            page = app.test_client().get(address, headers={"Accept-Language": language}, follow_redirects=True)
            assert page.status_code == 200 and _shows_both(page.text), f"{address} in {language}"


def test_a_visitor_sees_them_too(app):
    set_password(app.config["DATA_DIR"], "a long and strong one")
    visitor = app.test_client()
    with app.test_request_context():
        screens = [url_for(endpoint) for endpoint in (*VISITOR_TABS, "login.page")]
    for address in [*screens, "/albums/1", "/artists/1"]:
        page = visitor.get(address)
        assert page.status_code == 200 and _shows_both(page.text), address


def test_the_documentation_and_the_readme_have_the_notice_and_the_attribution():
    site = tomllib.loads((ROOT / "docs-site" / "zensical.toml").read_text(encoding="utf-8"))
    assert _shows_both(site["project"]["copyright"])
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert NOTICE in readme and "data provided by [Discogs](https://www.discogs.com/)" in readme
