"""Tests for the small helpers shared across the layers."""

from sleeve_shelf.domain import Artist, find_by_id, find_by_name, shown_names
from sleeve_shelf.web.context import parse_number


def test_an_item_is_found_by_its_id():
    artists = [Artist(1, "Tindersticks"), Artist(2, "Low")]

    assert find_by_id(artists, 2).name == "Low"
    assert find_by_id(artists, 3) is None
    assert find_by_id(artists, None) is None


def test_a_typed_number_may_have_a_decimal_comma():
    assert parse_number("0,5") == 0.5
    assert parse_number(" 42 ") == 42.0
    assert parse_number("") is None and parse_number("veel") is None


def test_a_name_is_shown_without_the_number_discogs_puts_behind_it():
    artists = [
        Artist(1, "Morphine (2)"),
        Artist(2, "Them (3) Featuring: Van Morrison"),
        Artist(3, "Bill Evans"),
        Artist(4, "Bill Evans (3)"),
        Artist(5, "(2)"),
        Artist(6, "Sunn O)))"),
    ]
    assert shown_names(artists) == {
        1: "Morphine",
        2: "Them Featuring: Van Morrison",
        # Without the number these two would be called the same.
        3: "Bill Evans",
        4: "Bill Evans (3)",
        5: "(2)",
        6: "Sunn O)))",
    }
    # An artist is found by the name as shown, and by the one Discogs has.
    assert find_by_name(artists, "morphine").id == find_by_name(artists, "Morphine (2)").id == 1
    assert find_by_name(artists, "Bill Evans").id == 3
    assert find_by_name(artists, "Nobody") is None
