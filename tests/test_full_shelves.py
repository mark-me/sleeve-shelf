"""Tests for the album-width figures worked out from measured shelves that are full."""

import re

import pytest

from sleeve_shelf.config import load_settings, save_settings
from sleeve_shelf.domain import Album, Artist, Cabinet, FormatTokens, Placement, Shelf, ShelfType, WidthConstants
from sleeve_shelf.library.full_shelves import (
    FiguresChanged,
    Refusal,
    accept_figures,
    described_figures,
    measured_shelves,
)
from sleeve_shelf.library.widths import apply_width_constants
from sleeve_shelf.persistence import BrowseQueries, JsonStore
from sleeve_shelf.web.app import create_app

LP = FormatTokens(disc_count=1)
HEAVY_DOUBLE = FormatTokens(disc_count=2, is_180_gram=True, is_gatefold=True)
BOX = FormatTokens(disc_count=4, is_compound=True)


@pytest.fixture
def store(tmp_path):
    """Shelf a: ten LPs (5 cm as estimated); b: a heavy double (1.5 cm) and an album measured at 2 cm.

    Shelf c holds a box set that is not measured, d is a showcase, e holds only a measured album, f
    has an estimated width, and g is filled by its measured album alone.
    """
    store = JsonStore(tmp_path)
    contents = {
        1: [(LP, None)] * 10,
        2: [(HEAVY_DOUBLE, None), (LP, 2.0)],
        3: [(LP, None), (BOX, None)],
        4: [(LP, None)],
        5: [(LP, 2.0)],
        6: [(LP, None)],
        7: [(LP, 3.0), (LP, None)],
    }
    widths = {1: 4.0, 2: 3.2, 3: 3.0, 4: 3.0, 5: 3.0, 6: 3.0, 7: 3.0}
    albums, placements = [], []
    for shelf_id, on_it in contents.items():
        for position, (tokens, manual) in enumerate(on_it):
            album_id = len(albums) + 1
            albums.append(Album(album_id, 1, f"Title {album_id}", format_tokens=tokens, manual_width_cm=manual))
            placements.append(Placement(album_id, shelf_id, position))
    store.save(Artist, [Artist(1, "Miles Davis")])
    store.save(Album, albums)
    store.save(Placement, placements)
    store.save(Cabinet, [Cabinet(1, "Kast")])
    store.save(Shelf, [
        Shelf(i, 1, "abcdefg"[i - 1], width_cm=width, position=i, width_measured=i != 6,
              is_showcase=i == 4, type=ShelfType.TOP_LOADER if i == 4 else None)
        for i, width in widths.items()
    ])
    apply_width_constants(store, load_settings(tmp_path).width_constants)
    return store


def test_one_full_shelf_scales_all_three_figures(store):
    # 4 cm for what is estimated at 5: a factor of 0.8.
    assert described_figures(store, [1])["new"] == WidthConstants(0.4, 0.12, 0.16)


def test_an_album_with_a_measured_width_counts_with_that_width(store):
    # 3.2 cm less the 2 cm measured leaves 1.2 for what is estimated at 1.5.
    assert described_figures(store, [2])["new"] == WidthConstants(0.4, 0.12, 0.16)


def test_several_shelves_count_together(store):
    store.save(Shelf, [Shelf(s.id, 1, s.name, width_cm=5.9 if s.id == 2 else s.width_cm, position=s.position,
                             width_measured=True) for s in store.load(Shelf) if s.id <= 2])
    # 4 + 3.9 cm for 5 + 1.5: a factor of 1.2153…, never rounded up.
    assert described_figures(store, [1, 2])["new"] == WidthConstants(0.607, 0.182, 0.243)


def test_a_shelf_nothing_can_be_worked_out_from_is_refused_with_the_reason(store):
    assert {shelf.name: shelf.refusal for shelf in measured_shelves(store)} == {
        "a": None,
        "b": None,
        "c": Refusal.UNMEASURED_BOX,
        "d": Refusal.SHOWCASE,
        "e": Refusal.NOTHING_ESTIMATED,
        "g": Refusal.MEASURED_ALBUMS_FILL_IT,
    }
    assert described_figures(store, [3, 4, 5, 6, 7])["new"] is None
    # Said to be full next to one that counts, it is left out.
    assert described_figures(store, [1, 3])["chosen"] == [1]


def test_accepting_estimates_every_album_again_and_leaves_measured_widths(store):
    accept_figures(store, [1], described_figures(store, [1])["key"])

    assert load_settings(store.data_dir).width_constants == WidthConstants(0.4, 0.12, 0.16)
    albums = {album.id: album for album in store.load(Album)}
    assert (albums[1].width_cm, albums[11].width_cm, albums[12].width_cm) == (0.4, 1.2, 2.0)
    assert BrowseQueries(store).shelf_fill()[1][1] == pytest.approx(4.0)
    # Worked out again from the same shelf, the figures stay what they are.
    assert described_figures(store, [1])["new"] == WidthConstants(0.4, 0.12, 0.16)


def test_a_full_shelf_never_comes_out_fuller_than_it_is(store):
    store.save(Shelf, [Shelf(1, 1, "a", width_cm=4.37, width_measured=True)])

    accept_figures(store, [1], described_figures(store, [1])["key"])

    filled = BrowseQueries(store).shelf_fill()[1][1]
    assert 4.36 < filled <= 4.37 + 1e-9


def test_figures_other_than_the_ones_shown_change_nothing(store):
    key = described_figures(store, [1])["key"]
    settings = load_settings(store.data_dir)
    settings.surcharge_gatefold_cm = 0.4
    save_settings(store.data_dir, settings)

    with pytest.raises(FiguresChanged):
        accept_figures(store, [1], key)
    with pytest.raises(FiguresChanged):
        accept_figures(store, [], "")

    assert load_settings(store.data_dir).base_width_cm == 0.5


def test_the_screen_shows_the_figures_and_changes_them_only_when_accepted(store):
    client = create_app(store.data_dir).test_client()
    for address in ("/albums/widths", "/storage/measure", "/settings/"):
        assert "/albums/widths/full-shelves" in client.get(address).text
    page = client.get("/albums/widths/full-shelves").text
    assert "10 albums in the app" in page and "estimated at 5.0 of 4.0 cm" in page
    assert "A box set or bundle on it is not measured yet." in page and "Kast &rsaquo; f" not in page
    assert "What the figures become" not in page and "Tick at least one shelf" not in page
    assert "Tick at least one shelf" in client.get("/albums/widths/full-shelves?work=1").text

    page = client.get("/albums/widths/full-shelves?shelf=1").text
    assert "What the figures become" in page and "0.12" in page
    assert load_settings(store.data_dir).base_width_cm == 0.5

    shown = re.search(r'name="shown" value="([^"]+)"', page).group(1)
    old = client.post("/albums/widths/full-shelves", data={"shelf": "1", "shown": "old"}, follow_redirects=True).text
    assert "so nothing was changed" in old and "What the figures become" in old
    done = client.post("/albums/widths/full-shelves", data={"shelf": "1", "shown": shown}, follow_redirects=True).text
    assert "every album is estimated again" in done and " checked" not in done
    assert load_settings(store.data_dir).base_width_cm == 0.4


def test_without_a_measured_shelf_the_screen_leads_to_measuring(store):
    store.save(Shelf, [Shelf(s.id, 1, s.name, width_cm=s.width_cm, position=s.position) for s in store.load(Shelf)])

    page = create_app(store.data_dir).test_client().get("/albums/widths/full-shelves").text

    assert "No shelf has a measured width yet." in page and "/storage/measure" in page
