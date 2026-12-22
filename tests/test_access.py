"""Tests for the owner's login: what a visitor may do, logging in, and the password."""

import io
import re

import pytest
from openpyxl import Workbook

from sleeve_shelf.cli import main
from sleeve_shelf.domain import Album
from sleeve_shelf.persistence import JsonStore

from sleeve_shelf.web.app import create_app
from sleeve_shelf.access import (
    MIN_PASSWORD_LENGTH,
    check_password,
    has_password,
    set_password,
)
from sleeve_shelf.web import login
from sleeve_shelf.web.help import ONLINE

PASSWORD = "a long and strong one"


def _workbook() -> io.BytesIO:
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Kastindeling"
    sheet.append(["Locatie", "Vak", "Cluster", "Era-band (artiest)", "Artiest", "Titel"])
    sheet.append(["Kast", "a", "Singer-Songwriter", "1970s", "Tom Waits", "Closing Time"])
    content = io.BytesIO()
    workbook.save(content)
    content.seek(0)
    return content


@pytest.fixture
def app(tmp_path, monkeypatch):
    # The test client speaks plain HTTP; the real cookie is HTTPS-only (see the test below).
    monkeypatch.setenv("SLEEVE_SHELF_HTTP_LOGIN", "1")
    login._failures.clear()
    login._listens.clear()
    login._pages.clear()
    login._reported.clear()
    app = create_app(tmp_path / "data")
    client = app.test_client()
    client.post("/setup/upload", data={"workbook": (_workbook(), "layout.xlsx")})
    client.post("/setup/confirm")
    return app


def test_without_a_password_everyone_is_the_owner(app):
    client = app.test_client()

    assert client.get("/dashboard/").status_code == 200
    assert client.get("/").status_code == 200
    page = client.get("/settings/").text
    assert "The app is open" in page and "Log in" not in page


def test_a_visitor_may_look_the_collection_up_and_nothing_more(app):
    set_password(app.config["DATA_DIR"], PASSWORD)
    visitor = app.test_client()

    # Looking up: Home, the collection, an album, an artist, the statistics, listening, the help.
    for page in ("/", "/browse", "/browse?q=closing", "/albums/1", "/artists/1", "/statistics/"):
        assert visitor.get(page).status_code == 200, page
    # The help is the built site, or GitHub Pages where none is built — never the login.
    assert visitor.get("/help/").headers["Location"] == "/help/user/"
    help_page = visitor.get("/help/user/")
    assert help_page.status_code == 200 or help_page.headers["Location"].startswith(ONLINE)
    # Every other screen asks for the login, and every change is refused.
    for page in ("/dashboard/", "/layout/", "/settings/", "/discogs/", "/unplaced", "/families/"):
        response = visitor.get(page)
        assert response.status_code == 302 and response.headers["Location"].startswith("/login"), page
    assert visitor.post("/move/", data={"kind": "album", "id": "1", "how": "end", "shelf": "0"}).status_code == 403
    assert visitor.post("/settings/password", data={"action": "remove"}).status_code == 403
    assert has_password(app.config["DATA_DIR"])

    # What a visitor sees: the block for looking things up and Help in the menu, without the
    # upkeep or its heading, and no actions on the pages.
    browse = visitor.get("/browse").text
    menu = browse[browse.index('id="main-nav"'):browse.index("</nav>")]
    for name in ("Home", "Browse / Search", "Connections", "Statistics"):
        assert f"<span>{name}</span>" in menu, name
    assert "<span>Worklist</span>" not in menu and "<span>Shelves</span>" not in menu and "Log in" in menu
    assert "ss-nav-block" not in menu
    assert "/unplaced" not in browse and "ss-nav-count" not in browse
    album = visitor.get("/albums/1").text
    assert 'id="listen"' in album and "/move/" not in album and "Measured width" not in album
    # A visitor has the album and its statistics; Manage asked for shows the album all the same.
    assert "tab=statistics" in album and "tab=manage" not in album
    assert "Measured width" not in visitor.get("/albums/1?tab=manage").text
    assert visitor.get("/albums/1?tab=statistics").status_code == 200
    artist = visitor.get("/artists/1").text
    assert "Tom Waits" in artist and 'name="start_year"' not in artist and "upload" not in artist
    assert 'href="/artists/"' not in artist


def test_the_owner_logs_in_stays_in_and_logs_out(app):
    set_password(app.config["DATA_DIR"], PASSWORD)
    owner = app.test_client()

    assert owner.post("/login", data={"password": "wrong"}).status_code == 401
    logged_in = owner.post("/login", data={"password": PASSWORD, "next": "/layout/"})
    assert logged_in.headers["Location"] == "/layout/"
    assert owner.get("/dashboard/").status_code == 200
    assert "Log out" in owner.get("/dashboard/").text
    # Only a page of this app is gone to after logging in.
    again = owner.post("/login", data={"password": PASSWORD, "next": "https://elsewhere.example/"})
    assert again.headers["Location"] == "/"

    # Logged out, the device is a visitor's, on Home.
    assert owner.post("/logout").headers["Location"] == "/"
    assert owner.get("/dashboard/").status_code == 302


def test_failed_logins_slow_down(app):
    set_password(app.config["DATA_DIR"], PASSWORD)
    stranger = app.test_client()

    for _ in range(login.FREE_ATTEMPTS):
        assert stranger.post("/login", data={"password": "guess"}).status_code == 401
    # From then on each attempt waits, even with the right password.
    stuck = stranger.post("/login", data={"password": PASSWORD})
    assert stuck.status_code == 429 and "Try again in" in stuck.text
    # Naming another address does not help: without trusted proxies it is not believed.
    spoofed = stranger.post("/login", data={"password": PASSWORD}, headers={"X-Forwarded-For": "203.0.113.9"})
    assert spoofed.status_code == 429


def test_changing_the_password_logs_out_other_devices(app):
    set_password(app.config["DATA_DIR"], PASSWORD)
    phone, laptop = app.test_client(), app.test_client()
    for device in (phone, laptop):
        device.post("/login", data={"password": PASSWORD})

    too_short = laptop.post("/settings/password", data={"current": PASSWORD, "new": "short", "repeat": "short"})
    assert "at least" in too_short.headers["Location"].replace("+", " ")
    laptop.post("/settings/password", data={"current": PASSWORD, "new": "another strong one", "repeat": "another strong one"})

    assert laptop.get("/dashboard/").status_code == 200
    assert phone.get("/dashboard/").status_code == 302
    assert check_password(app.config["DATA_DIR"], "another strong one")

    # Removing it opens the app again.
    laptop.post("/settings/password", data={"current": "another strong one", "action": "remove"})
    assert app.test_client().get("/dashboard/").status_code == 200


def test_a_visitor_s_listening_is_limited(app, monkeypatch):
    set_password(app.config["DATA_DIR"], PASSWORD)
    monkeypatch.setattr(login, "VISITOR_LISTENS", 2)

    class Deezer:
        def find_album(self, artist, title):
            return None

    app.config["DEEZER_CLIENT_FACTORY"] = Deezer
    visitor = app.test_client()
    assert [visitor.get("/albums/1/previews").status_code for _ in range(3)] == [200, 200, 429]
    assert visitor.get("/albums/1/previews").get_json()["busy"] is True


def test_a_visitor_opening_page_after_page_is_held_up_and_reported_once(app, monkeypatch, caplog):
    set_password(app.config["DATA_DIR"], PASSWORD)
    monkeypatch.setattr(login, "VISITOR_PAGES_PER_WINDOW", 3)
    visitor = app.test_client()

    assert [visitor.get("/browse").status_code for _ in range(3)] == [200, 200, 200]
    # Files are not counted: a shelf shows a hundred covers.
    assert visitor.get("/static/page.js").status_code == 200
    held_up = [visitor.get("/browse") for _ in range(2)]
    assert [r.status_code for r in held_up] == [429, 429]
    assert held_up[0].headers["Retry-After"] == str(login.VISITOR_PAGE_SECONDS)
    assert [r.message for r in caplog.records].count("Visitor held up for too many requests from 127.0.0.1") == 1

    # The owner, also from the same address, can log in and is never held up.
    owner = app.test_client()
    owner.post("/login", data={"password": PASSWORD})
    assert [owner.get("/browse").status_code for _ in range(5)] == [200] * 5


def test_logins_are_logged_so_guessing_shows(app, caplog):
    set_password(app.config["DATA_DIR"], PASSWORD)
    client = app.test_client()

    for _ in range(login.FREE_ATTEMPTS + 1):
        client.post("/login", data={"password": "guess"})
    client.post("/login", data={"password": "guess"})
    messages = [r.message for r in caplog.records]
    assert messages.count("Failed login from 127.0.0.1") == login.FREE_ATTEMPTS
    assert "Login refused, too many attempts, from 127.0.0.1" in messages
    assert PASSWORD not in caplog.text and "guess" not in caplog.text

    login._failures.clear()
    app.test_client().post("/login", data={"password": PASSWORD})
    assert "Owner logged in from 127.0.0.1" in [r.message for r in caplog.records]


def test_the_session_cookie_is_https_only_by_default(tmp_path, monkeypatch):
    monkeypatch.delenv("SLEEVE_SHELF_HTTP_LOGIN", raising=False)
    app = create_app(tmp_path / "data")

    assert app.config["SESSION_COOKIE_SECURE"] is True
    # The key that signs it belongs to the installation and is kept.
    assert (tmp_path / "data" / "session_key").read_text() == create_app(tmp_path / "data").secret_key.decode()


def test_the_password_is_set_from_the_command_line(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("SLEEVE_SHELF_DATA_DIR", str(tmp_path / "data"))
    answers = iter([PASSWORD, PASSWORD])
    monkeypatch.setattr("getpass.getpass", lambda prompt="": next(answers))

    main(["set-password"])

    assert check_password(tmp_path / "data", PASSWORD)
    assert len(PASSWORD) >= MIN_PASSWORD_LENGTH
    main(["set-password", "--remove"])
    assert not has_password(tmp_path / "data")


def test_behind_a_trusted_proxy_each_visitor_has_their_own_limit(tmp_path, monkeypatch):
    monkeypatch.setenv("SLEEVE_SHELF_HTTP_LOGIN", "1")
    monkeypatch.setenv("SLEEVE_SHELF_PROXIES", "1")
    login._failures.clear()
    app = create_app(tmp_path / "data")
    set_password(app.config["DATA_DIR"], PASSWORD)
    client = app.test_client()

    # The proxy adds the address it saw last; what the client wrote before that is not used.
    stranger = {"X-Forwarded-For": "198.51.100.7, 203.0.113.66"}
    for _ in range(login.FREE_ATTEMPTS):
        client.post("/login", data={"password": "guess"}, headers=stranger)
    assert client.post("/login", data={"password": PASSWORD}, headers=stranger).status_code == 429
    owner = client.post("/login", data={"password": PASSWORD}, headers={"X-Forwarded-For": "203.0.113.9"})
    assert owner.status_code == 302


def test_after_logging_in_only_a_page_of_this_app_is_gone_to(app):
    set_password(app.config["DATA_DIR"], PASSWORD)
    for target in ("https://elsewhere.example/", "//elsewhere.example", "/\\elsewhere.example", "/\telsewhere"):
        response = app.test_client().post("/login", data={"password": PASSWORD, "next": target})
        assert response.headers["Location"] == "/", target
    kept = app.test_client().post("/login", data={"password": PASSWORD, "next": "/layout/?room=Zolder"})
    assert kept.headers["Location"] == "/layout/?room=Zolder"


def test_a_login_is_tied_to_the_password_it_was_checked_against(app):
    from flask import session

    from sleeve_shelf.access import verified_key

    data_dir = app.config["DATA_DIR"]
    set_password(data_dir, PASSWORD)
    # The old password is checked, then changed by another request before the login ends.
    old = verified_key(data_dir, PASSWORD)
    set_password(data_dir, "a newer strong one")
    with app.test_request_context("/"):
        login.remember_owner(old)
        assert session["owner"]
        login.g.pop("is_owner", None)
        assert not login.is_owner()


def test_a_session_key_cut_short_is_made_anew(tmp_path):
    from sleeve_shelf.access import SESSION_KEY_FILE, session_key

    path = tmp_path / SESSION_KEY_FILE
    path.write_text("ab12")
    key = session_key(tmp_path)

    assert len(key) == 64 and path.read_text() == key.decode()
    assert path.stat().st_mode & 0o777 == 0o600
    assert session_key(tmp_path) == key


def test_a_login_holds_a_random_key_that_each_new_password_replaces(app):
    from sleeve_shelf.config import load_settings, save_settings

    data_dir = app.config["DATA_DIR"]
    first = set_password(data_dir, PASSWORD)
    second = set_password(data_dir, PASSWORD)
    # Random, not derived from the password: the same password gets another key.
    assert first != second and len(second) >= 40
    assert load_settings(data_dir).owner_login_key == second

    # A password set before login keys were kept gets one when it is next used.
    settings = load_settings(data_dir)
    settings.owner_login_key = None
    save_settings(data_dir, settings)
    client = app.test_client()
    client.post("/login", data={"password": PASSWORD})
    assert load_settings(data_dir).owner_login_key and client.get("/dashboard/").status_code == 200

    from sleeve_shelf.access import remove_password

    remove_password(data_dir)
    assert load_settings(data_dir).owner_login_key is None


def test_every_link_a_visitor_is_shown_opens_without_the_login(app):
    set_password(app.config["DATA_DIR"], PASSWORD)
    visitor = app.test_client()
    store = JsonStore(app.config["DATA_DIR"])
    album = store.load(Album)[0]

    shown = set()
    for page in ("/", "/browse", "/connections/", "/statistics/", f"/albums/{album.id}", f"/artists/{album.artist_id}"):
        text = visitor.get(page).text
        shown |= set(re.findall(r'href="(/[^"#]*)', text))
    # The help, the app's own files and logging in are not pages of the collection.
    links = {link.replace("&amp;", "&") for link in shown if not link.startswith(("/help/", "/static/", "/login"))}

    assert links
    for link in sorted(links):
        answer = visitor.get(link)
        assert not answer.headers.get("Location", "").startswith("/login"), link
        assert answer.status_code in (200, 302, 304), link
