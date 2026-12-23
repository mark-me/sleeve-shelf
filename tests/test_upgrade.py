"""An update loses nothing: the code as it is now opens the data every release left behind.

tests/upgrade/<release>/ holds a data directory made by that release's own code, and what the
release itself said was in it (tests/upgrade/make_data.py makes both). Each test starts this code on
a copy. When one fails, a change left the data of a release behind: read the old form too (see
_Table.renamed in persistence/store.py), or say under Update notes in the changelog what the owner
has to do.
"""

import json
import shutil
from pathlib import Path

import pytest

from sleeve_shelf.domain import Album, Artist, Cabinet, Cluster, Shelf
from sleeve_shelf.persistence import JsonStore
from sleeve_shelf.persistence.store import _TABLES
from sleeve_shelf.web.app import create_app
from upgrade.describe import describe
from upgrade.make_data import PASSWORD

UPGRADE = Path(__file__).parent / "upgrade"
RELEASES = sorted(path.parent.name for path in UPGRADE.glob("v*/expected.json"))

# Pages that ask something outside, serve a file, or are about something the data does not hold.
NOT_OPENED = {
    "albums.listen", "albums.previews", "albums.own_cover", "artists.picture", "covers.file", "static", "help.page",
    "discogs.remove_gone",
}
# Pages that may lead on to another one, depending on what there is.
MAY_LEAD_ON = {"albums.make_room", "layout.go", "login.page", "recognise.where"}
# The same pages as the owner looks at them otherwise.
OTHER_VIEWS = (
    "/browse?layout=proposal", "/browse?shelf=1", "/browse?q=Größe", "/layout/?layout=proposal",
    "/albums/1?tab=manage", "/albums/1?tab=statistics", "/artists/1?tab=manage", "/artists/1?tab=statistics",
    "/move/?kind=album&id=1&how=belongs", "/connections/?artist=1",
)


@pytest.fixture(params=RELEASES)
def upgraded(request, tmp_path):
    """This code on a copy of a release's data, with the owner logged in, and what the release said."""
    data = tmp_path / "data"
    shutil.copytree(UPGRADE / request.param / "data", data)
    client = create_app(data).test_client()
    answer = client.post("/login", data={"password": PASSWORD}, base_url="https://localhost")
    assert answer.status_code == 302, "the owner's password no longer opens the app"
    expected = json.loads((UPGRADE / request.param / "expected.json").read_text(encoding="utf-8"))
    return client, data, expected


def _open(client, address):
    return client.get(address, base_url="https://localhost")


def _held(data):
    """What the data directory holds, as JSON has it: a tuple is a list there."""
    return json.loads(json.dumps(describe(data)))


def _post(client, address, **form):
    answer = client.post(address, data=form, base_url="https://localhost")
    assert answer.status_code == 302 and "error=" not in answer.headers["Location"], address


def test_there_is_data_of_the_releases_since_v0_11_0():
    assert {"v0.11.0", "v0.12.0", "v0.13.0", "v1.0.0"} <= set(RELEASES)


def test_everything_is_still_there(upgraded):
    _client, data, expected = upgraded

    held = _held(data)

    for part, was in expected.items():
        assert held[part] == was, part


def test_every_screen_opens_and_changes_nothing(upgraded):
    client, data, expected = upgraded
    store = JsonStore(data)
    ids = {
        "album_id": [a.id for a in store.load(Album)],
        "artist_id": [a.id for a in store.load(Artist)],
        "cabinet_id": [c.id for c in store.load(Cabinet)],
        "cluster_id": [c.id for c in store.load(Cluster)],
        "shelf_id": [s.id for s in store.load(Shelf)],
    }
    app = client.application
    addresses = [(address, None) for address in OTHER_VIEWS]
    with app.test_request_context():
        for rule in app.url_map.iter_rules():
            if "GET" not in rule.methods or rule.endpoint in NOT_OPENED:
                continue
            # A new kind of page has to be told here what to open.
            unknown = rule.arguments - ids.keys()
            assert not unknown and len(rule.arguments) <= 1, f"{rule.endpoint}: which {unknown or rule.arguments}?"
            values = [{name: i} for name in rule.arguments for i in ids[name]] or [{}]
            addresses += [(app.url_for(rule.endpoint, **value), rule.endpoint) for value in values]

    failed = {}
    for address, endpoint in addresses:
        status = _open(client, address).status_code
        if status != 200 and not (status == 302 and endpoint in MAY_LEAD_ON):
            failed[address] = status

    assert failed == {}
    assert _held(data) == expected


def test_the_screens_show_the_collection(upgraded):
    client, _data, expected = upgraded

    for shelf, albums in expected["layout"].items():
        page = _open(client, "/browse?q=" + albums[0].split(" - ")[1].replace("&", "%26")).text
        assert shelf.split(" > ")[0] in page, shelf
    assert f"Saved versions ({len(expected['versions'])})" in _open(client, "/versions/").text
    assert "You are browsing the proposal" in _open(client, "/browse?layout=proposal").text


def test_the_owners_own_images_are_shown(upgraded):
    client, data, _expected = upgraded
    images = [("/artists/pictures/", "artist_pictures"), ("/albums/covers/", "album_covers")]

    for address, folder in images:
        files = [path.name for path in (data / folder).iterdir()]
        assert files
        assert all(_open(client, address + name).status_code == 200 for name in files)


def test_what_is_saved_again_keeps_everything(upgraded):
    """A file is rewritten whole with every change, which drops what the code does not know."""
    _client, data, expected = upgraded
    store = JsonStore(data)

    for entity in _TABLES:
        if store.exists(entity):
            store.save(entity, store.load(entity))

    assert _held(data) == expected


def test_the_reorganisation_goes_on_and_a_version_can_be_put_back(upgraded):
    client, data, expected = upgraded
    name, layout = list(expected["versions"].items())[-1]

    for _ in range(100):
        page = _open(client, "/reorganise/").text
        if 'name="step"' not in page:
            break
        _post(client, "/reorganise/step", step=page.split('name="step" value="')[1].split('"')[0].replace("&gt;", ">"))
    held = _held(data)
    target = expected["reorganisation"][0]["target"]
    assert {shelf: held["layout"][shelf] for shelf in target} == target

    _post(client, f"/versions/{name}/restore")
    assert _held(data)["layout"] == layout


def test_the_waiting_proposal_can_be_accepted(upgraded):
    client, data, expected = upgraded

    _post(client, "/proposal/accept")

    held = _held(data)
    assert held["layout"] == expected["proposal"]
    assert held["proposal"] == {}
