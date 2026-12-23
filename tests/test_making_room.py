"""Tests for making room on a full shelf: the fewest albums to pass on, and the screen that does it."""

import re

import pytest

from sleeve_shelf.config import Settings, load_settings, save_settings
from sleeve_shelf.domain import (
    Album,
    Artist,
    ArtistClusterAssignment,
    Cabinet,
    Cluster,
    LocationRule,
    LocationRuleTarget,
    Placement,
    Shelf,
    ShelfType,
)
from sleeve_shelf.library.versions import list_versions
from sleeve_shelf.persistence import JsonStore
from sleeve_shelf.shelving.making_room import carry_out_room, plan_room
from sleeve_shelf.shelving.placing import ShelvesChanged
from sleeve_shelf.sorting.making_room import StandingShelf, make_room
from sleeve_shelf.web.app import create_app

CONSTANTS = Settings().width_constants


def _shelf(shelf_id, width, *albums, cabinet=1):
    """A shelf holding these albums: an id alone is 1 cm wide, else (id, width)."""
    return StandingShelf(shelf_id, cabinet, width, tuple(a if isinstance(a, tuple) else (a, 1.0) for a in albums))


def _steps(pushes):
    return pushes if pushes is None else [(p.from_shelf_id, p.to_shelf_id, p.album_ids) for p in pushes]


def test_the_last_album_goes_to_the_start_of_the_next_shelf():
    shelves = [_shelf(1, 3, 1, 2, 3), _shelf(2, 3, 4)]

    assert _steps(make_room(shelves, 0, 1, 1.0, {})) == [(1, 2, (3,))]


def test_nothing_is_passed_on_when_it_fits():
    assert make_room([_shelf(1, 3, 1, 2)], 0, 1, 1.0, {}) == []


def test_a_full_neighbour_passes_albums_on_itself_and_the_furthest_goes_first():
    shelves = [_shelf(1, 2, 1, 2), _shelf(2, 2, 3, 4), _shelf(3, 2, 5)]

    assert _steps(make_room(shelves, 0, 1, 1.0, {})) == [(2, 3, (4,)), (1, 2, (2,))]


def test_the_side_that_moves_the_fewest_albums_is_chosen():
    # To the right one album is wide enough; to the left it takes two thin ones.
    shelves = [_shelf(1, 5, 1), _shelf(2, 3, (2, 0.5), (3, 0.5), (4, 2.0)), _shelf(3, 5, 5)]

    assert _steps(make_room(shelves, 1, 2, 1.0, {})) == [(2, 3, (4,))]


def test_albums_leave_on_both_sides_when_neither_has_room_for_all():
    shelves = [_shelf(1, 2, 1), _shelf(2, 3, 2, 3, 4), _shelf(3, 2, 5)]

    assert _steps(make_room(shelves, 1, 1, 2.0, {})) == [(2, 1, (2,)), (2, 3, (4,))]


def test_what_a_rule_binds_does_not_leave_its_cabinet():
    shelves = [_shelf(1, 2, 1, 2), _shelf(2, 9, 3, cabinet=2)]

    assert make_room(shelves, 0, 1, 1.0, {2: 1}) is None
    # Bound to the cabinet it goes to, or to the one it stays in, it may move.
    assert _steps(make_room(shelves, 0, 1, 1.0, {2: 2})) == [(1, 2, (2,))]
    assert _steps(make_room([shelves[0], _shelf(2, 9, 3)], 0, 1, 1.0, {2: 1})) == [(1, 2, (2,))]


def test_no_room_anywhere_and_an_album_wider_than_its_shelf_find_no_way():
    assert make_room([_shelf(1, 2, 1, 2), _shelf(2, 2, 3, 4)], 0, 1, 1.0, {}) is None
    assert make_room([_shelf(1, 2, 1, 2), _shelf(2, 9)], 0, 1, 3.0, {}) is None


def test_a_shelf_fuller_than_its_width_gets_no_fuller_and_is_not_emptied():
    shelves = [_shelf(1, 2, 1, 2, 3, 4), _shelf(2, 1, 5, 6), _shelf(3, 9)]

    assert _steps(make_room(shelves, 0, 2, 1.0, {})) == [(2, 3, (6,)), (1, 2, (4,))]


@pytest.fixture
def store(tmp_path):
    """Two artists of one cluster on two full shelves, a third shelf with room; an album waits.

    Every album is 1 cm wide. Album 9 of the first artist stands nowhere; its spot is on shelf 1,
    after album 2, before album 3 of the other artist.
    """
    store = JsonStore(tmp_path)
    store.save(Cluster, [Cluster(1, "Jazz", 0)])
    store.save(Artist, [Artist(1, "Miles Davis", start_year=1950), Artist(2, "Sonny Rollins", start_year=1950)])
    store.save(ArtistClusterAssignment, [ArtistClusterAssignment(1, 1, True), ArtistClusterAssignment(2, 1, True)])
    store.save(Album, [
        Album(i, artist, f"Title {i}", original_release_year=1950 + i, manual_width_cm=1.0)
        for i, artist in ((1, 1), (2, 1), (3, 2), (4, 2), (5, 2), (6, 2), (7, 2), (9, 1))
    ])
    store.save(Cabinet, [Cabinet(1, "Kast", position=0), Cabinet(2, "Box", position=1)])
    store.save(Shelf, [_real(1, 1, 3), _real(2, 1, 3), _real(3, 2, 9)])
    store.save(Placement, [
        Placement(1, 1, 0), Placement(2, 1, 1), Placement(3, 1, 2),
        Placement(4, 2, 0), Placement(5, 2, 1), Placement(6, 2, 2),
        Placement(7, 3, 0),
    ])
    return store


def _real(shelf_id, cabinet_id, width, **more):
    return Shelf(shelf_id, cabinet_id, "abc"[shelf_id - 1], width_cm=width, width_measured=True,
                 position=shelf_id, **more)


def _change_shelf(store, shelf):
    store.save(Shelf, [shelf if s.id == shelf.id else s for s in store.load(Shelf)])


def _rows(store):
    rows = {}
    for p in sorted(store.load(Placement), key=lambda p: (p.shelf_id, p.position)):
        rows.setdefault(p.shelf_id, []).append(p.album_id)
    return rows


def test_carrying_it_out_keeps_the_order_and_a_version_from_before(store):
    before = [a for row in _rows(store).values() for a in row]
    plan = plan_room(store, 9, CONSTANTS)
    assert _steps(plan.pushes) == [(2, 3, (6,)), (1, 2, (3,))]

    carry_out_room(store, 9, CONSTANTS, 50, plan.key)

    assert _rows(store) == {1: [1, 2, 9], 2: [3, 4, 5], 3: [6, 7]}
    assert [a for row in _rows(store).values() for a in row if a != 9] == before
    assert len(list_versions(store)) == 1
    # It stands there now: there is nothing left to make room for.
    assert plan_room(store, 9, CONSTANTS) is None


def test_a_plan_other_than_the_one_shown_or_larger_than_the_table_moves_nothing(store):
    before = _rows(store)
    key = plan_room(store, 9, CONSTANTS).key

    with pytest.raises(ShelvesChanged):
        carry_out_room(store, 9, CONSTANTS, 1, key)
    _change_shelf(store, _real(2, 1, 9))
    with pytest.raises(ShelvesChanged):
        carry_out_room(store, 9, CONSTANTS, 50, key)

    assert _rows(store) == before


def test_a_showcase_and_a_cabinet_outside_the_sorting_are_passed_by(store):
    _change_shelf(store, _real(2, 1, 9, is_showcase=True, type=ShelfType.TOP_LOADER))
    assert _steps(plan_room(store, 9, CONSTANTS).pushes) == [(1, 3, (3,))]

    store.save(Cabinet, [Cabinet(1, "Kast", position=0), Cabinet(2, "Box", position=1, outside_sorting=True)])
    assert plan_room(store, 9, CONSTANTS).pushes is None


def test_a_shelf_without_a_width_ends_the_row_only_when_albums_stand_on_it(store):
    _change_shelf(store, _real(2, 1, None))
    assert plan_room(store, 9, CONSTANTS).pushes is None

    store.save(Placement, [p for p in store.load(Placement) if p.shelf_id != 2])
    assert _steps(plan_room(store, 9, CONSTANTS).pushes) == [(1, 3, (3,))]


def test_a_location_rule_keeps_an_album_in_its_cabinet(store):
    store.save(LocationRule, [LocationRule(1, LocationRuleTarget.ALBUM, 6, 1)])

    assert plan_room(store, 9, CONSTANTS).pushes is None


def _client(store):
    return create_app(store.data_dir).test_client()


def _shown(page):
    return re.search(r'name="shown" value="([^"]+)"', page).group(1).replace("&gt;", ">")


def test_the_screen_names_the_albums_and_moves_them_only_when_asked(store):
    client = _client(store)
    before = _rows(store)
    for address in ("/albums/9?tab=manage", "/unplaced", "/dashboard/"):
        assert "/albums/9/make-room" in client.get(address).text

    page = client.get("/albums/9/make-room").text

    assert "2 albums go to the shelf next to them" in page
    assert page.index("From Kast › b to the start of Box › c") < page.index("Title 6")
    assert page.index("Title 6") < page.index("From Kast › a to the start of Kast › b") < page.rindex("Title 3")
    assert "widths are estimates" not in page
    assert _rows(store) == before

    done = client.post("/albums/9/make-room", data={"shown": _shown(page)}, follow_redirects=True).text

    assert "Put at the suggested spot." in done
    assert _rows(store)[1] == [1, 2, 9]
    # Asked again there is nothing to do, and the album's page is shown.
    assert client.get("/albums/9/make-room").status_code == 302
    assert client.get("/albums/99/make-room").status_code == 302


def test_the_screen_says_when_the_shelves_changed_since(store):
    client = _client(store)
    before = _rows(store)

    page = client.post("/albums/9/make-room", data={"shown": "old"}, follow_redirects=True).text

    assert "The shelves changed since you looked, so nothing was moved." in page
    assert _rows(store) == before


def test_without_room_or_beyond_a_table_full_a_proposal_is_offered(store):
    client = _client(store)
    settings = load_settings(store.data_dir)
    settings.table_records = 1
    save_settings(store.data_dir, settings)
    page = client.get("/albums/9/make-room").text
    assert "Making room would move 2 albums, more than the 1 that fit on your table." in page
    assert "/proposal/" in page and 'name="shown"' not in page

    _change_shelf(store, _real(3, 2, 1))
    assert "No shelf that can be reached from here has room." in client.get("/albums/9/make-room").text


def test_estimated_widths_are_said(store):
    store.save(Shelf, [Shelf(s.id, s.cabinet_id, s.name, width_cm=s.width_cm, position=s.position)
                       for s in store.load(Shelf)])
    client = _client(store)

    assert "the shelf may have room after all" in client.get("/albums/9/make-room").text
    # In a list an estimate says little; the album's own page has the way to make room.
    assert "/albums/9/make-room" not in client.get("/unplaced").text
    assert "/albums/9/make-room" in client.get("/albums/9?tab=manage").text
