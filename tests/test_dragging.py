"""Tests for dragging on Layout at every level, and a drag in the proposal moving the rest on."""

import io

import pytest
from openpyxl import Workbook

from sleeve_shelf.config import load_settings, save_settings
from sleeve_shelf.domain import (
    Album,
    Cluster,
    LocationRule,
    Placement,
    ProposedPlacement,
    Shelf,
    ShelfType,
    clusters_in_order,
)
from sleeve_shelf.persistence import JsonStore
from sleeve_shelf.web.app import create_app

HEADER = ["Locatie", "Vak", "Cluster", "Era-band (artiest)", "Jaar artiest", "Artiest", "Titel",
          "Formaat", "Sorteerjaar (origineel)", "Jaarbron"]
LAYOUT = [
    ["Kast", "a", "Jazz", "voor 1960", 1949, "Chet Baker", "Chet", "LP, Album", 1959, "origineel jaar (opgezocht)"],
    ["Kast", "a", "Jazz", "voor 1960", 1949, "Chet Baker", "Sings", "LP, Album", 1954, "origineel jaar (opgezocht)"],
    ["Kast", "a", "Jazz", "voor 1960", 1944, "Art Blakey", "Moanin'", "LP, Album", 1958, "origineel jaar (opgezocht)"],
    ["Kast", "b", "Rock", "1960s", 1967, "The Stooges", "Fun House", "LP, Album", 1970, "origineel jaar (opgezocht)"],
    ["Kast", "b", "Rock", "1960s", 1967, "The Stooges", "Box", "6xLP, Comp + Box", 2010, "origineel jaar (opgezocht)"],
]
SHELVES = [["Kast", "a", 3, "1"], ["Kast", "b", 3, "2"], ["Kast", "c", 3, "3"]]


@pytest.fixture
def client(tmp_path):
    client = create_app(tmp_path / "data").test_client()
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Kastindeling"
    sheet.append(HEADER)
    for row in LAYOUT:
        sheet.append(row)
    sheet = workbook.create_sheet("Vakoverzicht")
    sheet.append(["Locatie", "Vak", "Capaciteit", "Toegankelijkheid"])
    for row in SHELVES:
        sheet.append(row)
    content = io.BytesIO()
    workbook.save(content)
    content.seek(0)
    client.post("/setup/upload", data={"workbook": (content, "layout.xlsx")})
    client.post("/setup/confirm")
    # Three LPs to a shelf, filled to the brim.
    settings = load_settings(client.application.config["DATA_DIR"])
    settings.shelf_room_percent = 0
    save_settings(client.application.config["DATA_DIR"], settings)
    return client


def _store(client) -> JsonStore:
    return JsonStore(client.application.config["DATA_DIR"])


def _proposed(client) -> dict[int, list[int]]:
    shelves: dict[int, list[int]] = {}
    for p in sorted(_store(client).load(ProposedPlacement), key=lambda p: (p.shelf_id, p.position)):
        shelves.setdefault(p.shelf_id, []).append(p.album_id)
    return shelves


def _drag(client, **payload):
    return client.post("/layout/drag?layout=proposal", json=payload)


def test_the_level_switch_offers_families_and_clusters_in_the_proposal_only(client):
    shelves = client.get("/layout/").text
    assert "level=album" in shelves and "level=cluster" not in shelves and "level=family" not in shelves
    # Asked for on the shelves, a cluster falls back to artists.
    assert 'data-albums="1,2"' in client.get("/layout/?level=cluster").text
    assert 'data-albums="1"' in client.get("/layout/?level=album").text

    client.post("/proposal/generate", data={"order": "strict"})
    proposal = client.get("/layout/?layout=proposal").text
    assert "level=family" in proposal and "level=cluster" in proposal


def test_a_cluster_block_holds_the_whole_cluster(client):
    client.post("/proposal/generate", data={"order": "strict"})
    jazz = next(c.id for c in _store(client).load(Cluster) if c.name == "Jazz")

    page = client.get("/layout/?layout=proposal&level=cluster").text

    assert f'data-whole="1,2,3" data-rule="cluster:{jazz}"' in page
    assert "ss-block-group" in page


def test_a_drag_in_the_proposal_moves_what_stands_behind_on(client):
    client.post("/proposal/generate", data={"order": "strict"})
    assert _proposed(client) == {1: [1, 2, 3], 2: [4]}
    before = _store(client).load(Placement)

    # Fun House to the front of the first shelf: Moanin' moves on to the next shelf.
    done = _drag(client, albums=[4], shelf=1, following=[1, 2, 3])

    assert done.status_code == 200 and done.get_json()["left_out"] == 0
    assert _proposed(client) == {1: [4, 1, 2], 2: [3]}
    # The shelves themselves are untouched.
    assert _store(client).load(Placement) == before


def test_what_runs_off_the_last_shelf_is_left_without_a_place(client):
    store = _store(client)
    shelves = store.load(Shelf)
    for shelf in shelves:
        # Room for four albums in all; the third shelf has no width and is skipped.
        shelf.width_cm = {1: 1.5, 2: 0.5}.get(shelf.id)
    store.save(Shelf, shelves)
    albums = store.load(Album)
    for album in albums:
        if album.id == 5:
            album.manual_width_cm = 0.5
    store.save(Album, albums)
    client.post("/proposal/generate", data={"order": "strict"})
    assert _proposed(client) == {1: [1, 2, 3], 2: [4]}

    done = _drag(client, albums=[5], shelf=1, following=[1, 2, 3]).get_json()

    assert done["left_out"] == 1
    assert _proposed(client) == {1: [5, 1, 2], 2: [3]}

    # Undo puts back what moved on, and the box set in the tray.
    assert client.post("/layout/put-back?layout=proposal", json=done["undo"]).status_code == 200
    assert _proposed(client) == {1: [1, 2, 3], 2: [4]}


def test_a_cluster_dragged_moves_whole_and_its_order_can_be_kept(client):
    client.post("/proposal/generate", data={"order": "strict"})
    store = _store(client)
    rock = next(c.id for c in store.load(Cluster) if c.name == "Rock")

    _drag(client, albums=[4], shelf=1, following=[1, 2, 3], rule=f"cluster:{rock}")
    assert _proposed(client) == {1: [4, 1, 2], 2: [3]}
    assert [c.name for c in clusters_in_order(store.load(Cluster))] == ["Jazz", "Rock"]

    assert client.post("/layout/cluster-order?layout=proposal").status_code == 200
    assert [c.name for c in clusters_in_order(store.load(Cluster))] == ["Rock", "Jazz"]


def test_dragging_a_cluster_out_of_its_cabinet_asks_whether_the_rule_moves_along(client):
    client.post("/storage/cabinets/new", data={"name": "Extern"})
    client.post("/storage/cabinets/2/shelves/new", data={"name": "x", "width_cm": "5", "type": "", "layer": ""})
    client.post("/rules/new", data={"target_type": "cluster", "target": "rock", "cabinet_id": "2"})
    client.post("/proposal/generate", data={"order": "strict"})
    store = _store(client)
    rock = next(c.id for c in store.load(Cluster) if c.name == "Rock")
    assert _proposed(client)[4] == [4, 5]

    asked = _drag(client, albums=[4, 5], shelf=2, following=[], rule=f"cluster:{rock}").get_json()
    assert asked == {"ask": {"from": "Extern", "to": "Kast"}}
    # Asking changes nothing.
    assert _proposed(client)[4] == [4, 5]

    # Kept: Fun House stands where it was dropped; the rule still names Extern.
    kept = _drag(client, albums=[4, 5], shelf=2, following=[], rule=f"cluster:{rock}", rule_moves=False).get_json()
    assert _proposed(client)[2] == [4]
    assert [r.cabinet_id for r in store.load(LocationRule)] == [2]
    client.post("/layout/put-back?layout=proposal", json=kept["undo"])
    assert _proposed(client)[4] == [4, 5]

    # Moved along: the rule names Kast now, and Undo puts it back too.
    moved = _drag(client, albums=[4, 5], shelf=2, following=[], rule=f"cluster:{rock}", rule_moves=True).get_json()
    assert [r.cabinet_id for r in store.load(LocationRule)] == [1]
    # The rule does not reserve Kast: what stood there stays, and Fun House joins it where dropped.
    assert _proposed(client)[1] == [1, 2, 3] and _proposed(client)[2] == [4]
    client.post("/layout/put-back?layout=proposal", json=moved["undo"])
    assert [r.cabinet_id for r in store.load(LocationRule)] == [2]
    assert _proposed(client)[4] == [4, 5]


def test_a_drag_on_a_showcase_stays_where_it_was_dropped(client):
    store = _store(client)
    shelves = store.load(Shelf)
    for shelf in shelves:
        if shelf.id == 3:
            shelf.type, shelf.is_showcase = ShelfType.TOP_LOADER, True
    store.save(Shelf, shelves)
    client.post("/proposal/generate", data={"order": "strict"})
    assert _proposed(client) == {1: [1, 2, 3], 2: [4]}

    _drag(client, albums=[1], shelf=3, following=[])

    # Chet leaves the row; the showcase takes it as it is, and nothing else needs to move.
    assert _proposed(client) == {1: [2, 3], 2: [4], 3: [1]}


def test_a_drag_meant_for_the_proposal_is_refused_without_one(client):
    assert _drag(client, albums=[4], shelf=1, following=[]).status_code == 409
    client.post("/proposal/generate", data={"order": "strict"})
    assert _drag(client, albums=[4, 4], shelf=1, following=[]).status_code == 409
    assert _drag(client, albums=[99], shelf=1, following=[]).status_code == 409
    assert _drag(client, albums=["x"], shelf=1).status_code == 400
