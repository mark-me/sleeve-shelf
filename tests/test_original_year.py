"""Tests for an album's original year: confirmed by hand on its Manage tab, or from Discogs."""

from datetime import datetime

import pytest

from sleeve_shelf.domain import Album, Artist, MasterEnrichment, ReleaseEnrichment
from sleeve_shelf.fetching.enrichment import apply_enrichment
from sleeve_shelf.library.albums import set_original_year
from sleeve_shelf.persistence import JsonStore

NOW = datetime(2026, 1, 1)


@pytest.fixture
def store(tmp_path):
    store = JsonStore(tmp_path)
    store.save(Artist, [Artist(1, "David Bowie")])
    store.save(Album, [
        Album(1, 1, "Space Oddity", release_id=10, original_release_year=1972),
        Album(2, 1, "Low", release_id=20, original_release_year=1977),
        Album(3, 1, "Unlinked", original_release_year=1980, original_year_confirmed=True),
    ])
    store.save(ReleaseEnrichment, [
        ReleaseEnrichment(10, (), 100, NOW, year=1980),
        ReleaseEnrichment(20, (), 200, NOW, year=1983),
    ])
    # The master of the second album was not fetched.
    store.save(MasterEnrichment, [MasterEnrichment(100, 1972, NOW)])
    return store


def _year(store, album_id):
    album = next(album for album in store.load(Album) if album.id == album_id)
    return album.original_release_year, album.original_year_confirmed


def test_a_year_set_by_hand_survives_a_sync_until_it_is_cleared(store):
    set_original_year(store, 1, 1969)
    apply_enrichment(store)
    assert _year(store, 1) == (1969, True)

    set_original_year(store, 1, None)
    assert _year(store, 1) == (1972, False)


def test_a_cleared_year_is_that_of_the_pressing_without_a_master_and_unknown_without_a_release(store):
    set_original_year(store, 2, None)
    set_original_year(store, 3, None)
    assert (_year(store, 2), _year(store, 3)) == ((1983, False), (None, False))


def test_an_unknown_album_changes_nothing(store):
    before = store.load(Album)
    set_original_year(store, 99, 1969)
    assert store.load(Album) == before
