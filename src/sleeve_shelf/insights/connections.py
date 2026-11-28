"""The network as the Connections screen and an album's page need it, from the collection as it stands.

And the pairs of names the owner said are not related.
"""

from sleeve_shelf.config import load_settings
from sleeve_shelf.domain import (
    Album,
    Artist,
    ArtistClusterAssignment,
    ArtistEnrichment,
    MusicianEnrichment,
    Cluster,
    ReleaseEnrichment,
    UnrelatedArtists,
)
from sleeve_shelf.insights.network import Network, Tied, build, songs_elsewhere, tied_albums
from sleeve_shelf.insights.ties import Tie, musicians_as_points, side_players
from sleeve_shelf.persistence import JsonStore


def ties_of(store: JsonStore, shown: Network, artist_id: int, leave_out: frozenset[Tie] = frozenset()) -> list[Tied]:
    """The ties of one artist in the network, with the albums that show them.

    Args:
        store: The store of the collection.
        shown: The network.
        artist_id: The artist.
        leave_out: Kinds of tie: artists tied only by these are not among them.

    Returns:
        The ties, the closest first.
    """
    releases = store.load(ReleaseEnrichment)
    albums = store.load(Album)
    around = [pair for pair in shown.around(artist_id) if set(pair[1].ties) - leave_out]
    left_out = load_settings(store.data_dir).labels_left_out
    return tied_albums(around, artist_id, store.load(Artist), albums, releases, left_out)


def album_songs_elsewhere(store: JsonStore, album_id: int) -> list[tuple[str, tuple[int, ...]]]:
    """The songs of an album that other albums of the collection have too.

    Args:
        store: The store of the collection.
        album_id: The album.

    Returns:
        As songs_elsewhere gives them.
    """
    if not store.exists(ReleaseEnrichment):
        return []
    return songs_elsewhere(album_id, store.load(Artist), store.load(Album), store.load(ReleaseEnrichment))


def musicians_of(store: JsonStore) -> set[int]:
    """The musicians without an album who are a point of their own in the network.

    Args:
        store: The store of the collection.

    Returns:
        Their Discogs ids; a set of the caller's own.
    """
    if not store.exists(Artist):
        return set()

    def work() -> set[int]:
        artists = store.load(Artist)
        players = side_players(artists, store.load(Album), store.load(ArtistEnrichment), store.load(ReleaseEnrichment))
        return musicians_as_points(players, artists)

    return set(store.remembered("musicians", work))


def network(store: JsonStore) -> Network:
    """The network of the collection as it stands.

    Args:
        store: The store of the collection.

    Returns:
        The network.
    """
    if not store.exists(Artist):
        return Network((), (), ())

    def work() -> Network:
        return build(
            store.load(Artist),
            store.load(Album),
            # The musicians' first: should one have become an artist, the artist's own record holds.
            [*store.load(MusicianEnrichment), *store.load(ArtistEnrichment)],
            store.load(ReleaseEnrichment),
            store.load(ArtistClusterAssignment),
            store.load(Cluster),
            load_settings(store.data_dir).labels_left_out,
            unrelated_pairs(store),
        )

    # The page and its data each ask for it, and it takes a second: nothing in it can be changed.
    return store.remembered("network", work)


def unrelated_pairs(store: JsonStore) -> set[tuple[int, int]]:
    """The artists the user says are not related.

    Args:
        store: The store of the collection.

    Returns:
        The pairs, each with the lower id first.
    """
    return {(pair.one, pair.other) for pair in store.load(UnrelatedArtists)}


def set_unrelated(store: JsonStore, one: int, other: int, unrelated: bool) -> None:
    """Say that a name inside another does not make two artists related, or take that back.

    Args:
        store: The store of the collection.
        one: One artist.
        other: The other artist.
        unrelated: True to say so, False to take it back.
    """
    pair = UnrelatedArtists(min(one, other), max(one, other))
    pairs = [existing for existing in store.load(UnrelatedArtists) if existing != pair]
    store.save(UnrelatedArtists, [*pairs, pair] if unrelated else pairs)
