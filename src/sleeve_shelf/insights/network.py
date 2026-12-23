"""The network of the artists of the collection and what ties them together.

Members and other names from Discogs, one name inside another, families, one credited on an album of
the other, the same song on albums of both, and the same record label. No storage in here.
"""

import heapq
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass, replace

from sleeve_shelf.domain import (
    shown_names,
    Album,
    Artist,
    ArtistClusterAssignment,
    ArtistEnrichment,
    Cluster,
    ReleaseEnrichment,
    artist_ids_by_discogs_id,
    in_order,
    sort_name,
)
from sleeve_shelf.insights.ties import (
    Tie,
    LOOSE_TIES,
    song_key,
    OnRecord,
    collection_songs,
    credited_on_albums,
    side_players,
    musicians_as_points,
    labels_of_albums,
)
from sleeve_shelf.sorting.families import names_inside


# The ties that show all of the other's albums; a credit or a song shows the albums it is on.
_ALL_ALBUMS = frozenset({Tie.NAME, Tie.MEMBER, Tie.BILLING, Tie.FAMILY})


@dataclass(frozen=True, slots=True)
class Point:
    """An artist in the network.

    Attributes:
        artist_id: The artist; below zero for a musician without an album.
        name: The name.
        albums: How many albums it has, or is on for a musician.
        cluster_id: Its cluster, if any.
    """

    artist_id: int
    name: str
    albums: int
    cluster_id: int | None

    @property
    def is_musician(self) -> bool:
        """A musician without an album in the collection: no artist, so its id is below zero."""
        return self.artist_id < 0


@dataclass(frozen=True, slots=True)
class Link:
    """What ties two artists.

    Attributes:
        one: The lower id of the two.
        other: The higher id.
        ties: The kinds of tie, the closest first.
        songs: The songs both have albums with, as the first of them titles it; with SONGS only.
        on_record: Who of the two is credited on which album of the other; with CREDIT only.
        labels: The record labels both have albums on; with LABEL only.
    """

    one: int
    other: int
    ties: tuple[Tie, ...]
    songs: tuple[str, ...] = ()
    on_record: tuple[OnRecord, ...] = ()
    labels: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class Network:
    """The artists of the collection and what ties them.

    Attributes:
        points: The artists.
        links: What ties them.
        clusters: The clusters in their order on the shelves, as (id, name).
    """

    points: tuple[Point, ...]
    links: tuple[Link, ...]
    clusters: tuple[tuple[int, str], ...]

    def around(self, artist_id: int) -> list[tuple[Point, Link]]:
        """The artists tied to this one, with what ties them.

        Args:
            artist_id: The artist.

        Returns:
            The artists and their links: the closest tie first, then the most songs, then by name.
        """
        points = {point.artist_id: point for point in self.points}
        found = [
            (points[link.other if link.one == artist_id else link.one], link)
            for link in self.links
            if artist_id in (link.one, link.other)
        ]
        order = list(Tie)
        return sorted(
            found,
            key=lambda pair: (order.index(pair[1].ties[0]), -len(pair[1].songs), sort_name(pair[0].name)),
        )


@dataclass(frozen=True, slots=True)
class TiedAlbum:
    """An album that shows a tie.

    Attributes:
        album_id: The album.
        songs: The shared songs it has.
        credits: Who of the two is credited on it.
        labels: The shared labels it is on.
    """

    album_id: int
    songs: tuple[str, ...] = ()
    credits: tuple[OnRecord, ...] = ()
    labels: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class Tied:
    """An artist tied to the one in the middle, with the albums to take from the shelf.

    Attributes:
        point: The other artist.
        link: What ties the two.
        theirs: The other's albums: all of them with a band, a family or a name; with only a song, a
            credit or a label between the two, those it is on.
        mine: The albums of the artist in the middle with a shared song or label, or the other's
            credit.
    """

    point: Point
    link: Link
    theirs: tuple[TiedAlbum, ...]
    mine: tuple[TiedAlbum, ...] = ()


def _shared_songs(
    artist_id: int, artists: list[Artist], albums: list[Album], releases: list[ReleaseEnrichment]
) -> dict[int, dict[int, list[str]]]:
    """Per other artist: the songs on each album, of those shared with this artist."""
    shared: dict[int, dict[int, list[str]]] = {}
    for _, heard in collection_songs(artists, albums, releases):
        having = {h.artist_id for h in heard}
        if artist_id not in having:
            continue
        for other in having:
            for h in heard:
                if h.artist_id in (artist_id, other):
                    titles = shared.setdefault(other, {}).setdefault(h.album_id, [])
                    if h.title not in titles:
                        titles.append(h.title)
    return shared


def _albums_showing(
    owned: list[Album],
    link: Link,
    songs: dict[int, list[str]],
    album_labels: dict[int, dict[int, str]],
    every: bool = False,
) -> tuple[TiedAlbum, ...]:
    """Those of an artist's albums that show the tie, or all of them with every."""
    on_record: dict[int, list[OnRecord]] = {}
    for entry in link.on_record:
        on_record.setdefault(entry.album_id, []).append(entry)

    def shared_labels(album_id: int) -> tuple[str, ...]:
        return tuple(name for name in album_labels.get(album_id, {}).values() if name in link.labels)

    return tuple(
        TiedAlbum(album.id, tuple(songs.get(album.id, ())), tuple(on_record.get(album.id, ())), shared_labels(album.id))
        for album in owned
        if every or album.id in songs or album.id in on_record or shared_labels(album.id)
    )


def tied_albums(
    around: list[tuple[Point, Link]],
    artist_id: int,
    artists: list[Artist],
    albums: list[Album],
    releases: list[ReleaseEnrichment],
    labels_left_out: Iterable[str] = (),
) -> list[Tied]:
    """The ties of an artist with the albums that show them, oldest first.

    Args:
        around: The artists tied to it, with their links.
        artist_id: The artist in the middle.
        artists: All artists.
        albums: All albums.
        releases: The cached releases.
        labels_left_out: Labels that tie no one.

    Returns:
        One entry per tie.
    """
    by_artist: dict[int, list[Album]] = {}
    for album in sorted(albums, key=lambda a: (a.original_release_year or 9999, sort_name(a.title), a.id)):
        by_artist.setdefault(album.artist_id, []).append(album)
    album_labels = labels_of_albums(artists, albums, releases, labels_left_out)
    shared = _shared_songs(artist_id, artists, albums, releases)
    result = []
    for point, link in around:
        songs = shared.get(point.artist_id, {}) if Tie.SONGS in link.ties else {}
        every = bool(_ALL_ALBUMS & set(link.ties))
        result.append(
            Tied(
                point,
                link,
                _albums_showing(by_artist.get(point.artist_id, []), link, songs, album_labels, every),
                _albums_showing(by_artist.get(artist_id, []), link, songs, album_labels),
            )
        )
    return result


class _Ties:
    """What ties which two artists, as it is found; each pair with the lower id first."""

    def __init__(self) -> None:
        self.ties: dict[tuple[int, int], set[Tie]] = {}
        self.songs_of: dict[tuple[int, int], set[str]] = {}
        self.on_record: dict[tuple[int, int], list[OnRecord]] = {}
        self.labels_of: dict[tuple[int, int], set[str]] = {}

    def tie(self, one: int, other: int, kind: Tie) -> None:
        if one != other:
            self.ties.setdefault((min(one, other), max(one, other)), set()).add(kind)

    def links(self, title_of: dict[str, str]) -> tuple[Link, ...]:
        order = list(Tie)
        return tuple(
            Link(
                one,
                other,
                tuple(sorted(kinds, key=order.index)),
                tuple(sorted((title_of[key] for key in self.songs_of.get((one, other), ())), key=song_key)),
                tuple(self.on_record.get((one, other), ())),
                tuple(sorted(self.labels_of.get((one, other), ()), key=sort_name)),
            )
            for (one, other), kinds in sorted(self.ties.items())
        )


def _tie_from_discogs(found: _Ties, artists: list[Artist], artist_records: list[ArtistEnrichment]) -> None:
    by_did = artist_ids_by_discogs_id(artists)
    for record in artist_records:
        artist_id = by_did.get(record.discogs_artist_id)
        if artist_id is None:
            continue
        for kind, discogs_ids in ((Tie.NAME, record.alias_ids), (Tie.MEMBER, record.member_ids), (Tie.MEMBER, record.group_ids)):
            for other in (by_did[d] for d in discogs_ids or () if d in by_did):
                found.tie(artist_id, other, kind)


def _tie_families(found: _Ties, artists: list[Artist]) -> None:
    families: dict[int, list[int]] = {}
    for artist in artists:
        if artist.alias_group_id is not None:
            families.setdefault(artist.alias_group_id, []).append(artist.id)
    for members in families.values():
        for index, one in enumerate(members):
            for other in members[index + 1 :]:
                found.tie(one, other, Tie.FAMILY)


def _tie_by_songs(
    found: _Ties, artists: list[Artist], albums: list[Album], releases: list[ReleaseEnrichment]
) -> dict[str, str]:
    """Tie the artists with an album that has the same song; returns each song's title as first found."""
    title_of: dict[str, str] = {}
    for key, heard in collection_songs(artists, albums, releases):
        title_of.setdefault(key, heard[0].title)
        having = sorted({h.artist_id for h in heard})
        for index, one in enumerate(having):
            for other in having[index + 1 :]:
                found.tie(one, other, Tie.SONGS)
                found.songs_of.setdefault((one, other), set()).add(key)
    return title_of


def _tie_musicians(
    found: _Ties,
    artists: list[Artist],
    albums: list[Album],
    artist_records: list[ArtistEnrichment],
    releases: list[ReleaseEnrichment],
) -> tuple[Point, ...]:
    """Tie the musicians without an album to the artists they play with; returns their points.

    A musician without an album in the collection has an id of its own, below those of artists.
    """
    players = side_players(artists, albums, artist_records, releases)
    musicians = musicians_as_points(players, artists)
    names: dict[int, str] = {}
    on_albums: Counter[int] = Counter()
    for player in players:
        if player.discogs_id in musicians:
            point = -player.discogs_id
            found.tie(point, player.album_artist_id, Tie.SESSION)
            found.on_record.setdefault((point, player.album_artist_id), []).append(
                OnRecord(player.album_id, player.album_title, player.album_artist_id, point, player.name, player.roles)
            )
            names[point] = player.name
            on_albums[point] += 1
    return tuple(Point(point, name, on_albums[point], None) for point, name in sorted(names.items()))


def _tie_musicians_to_bands(
    found: _Ties, musicians: tuple[Point, ...], artists: list[Artist], artist_records: list[ArtistEnrichment]
) -> None:
    """Tie a musician without an album to the bands of the collection Discogs lists them in.

    Percy Heath plays on a dozen albums of others and is a point of his own; through this he is
    tied to the Modern Jazz Quartet as well, as two artists in a band together are. Read from both
    records, as ties between artists are: the band's members, and the musician's own groups when
    their record is cached, since one may name what the other leaves out.
    """
    by_did = artist_ids_by_discogs_id(artists)
    points = {-point.artist_id for point in musicians}
    for record in artist_records:
        band = by_did.get(record.discogs_artist_id)
        if band is not None:
            for member in record.member_ids or ():
                if member in points:
                    found.tie(-member, band, Tie.MEMBER)
        if record.discogs_artist_id in points:
            for group in record.group_ids or ():
                if group in by_did:
                    found.tie(-record.discogs_artist_id, by_did[group], Tie.MEMBER)


def _tie_by_labels(
    found: _Ties,
    artists: list[Artist],
    albums: list[Album],
    releases: list[ReleaseEnrichment],
    labels_left_out: Iterable[str],
) -> None:
    artists_on: dict[int, set[int]] = {}
    label_names: dict[int, str] = {}
    owner_of = {album.id: album.artist_id for album in albums}
    for album_id, labels in labels_of_albums(artists, albums, releases, labels_left_out).items():
        for label_id, name in labels.items():
            artists_on.setdefault(label_id, set()).add(owner_of[album_id])
            label_names[label_id] = name
    for label_id, on_label in artists_on.items():
        having = sorted(on_label)
        for index, one in enumerate(having):
            for other in having[index + 1 :]:
                found.tie(one, other, Tie.LABEL)
                found.labels_of.setdefault((one, other), set()).add(label_names[label_id])


def build(
    artists: list[Artist],
    albums: list[Album],
    artist_records: list[ArtistEnrichment],
    releases: list[ReleaseEnrichment],
    assignments: list[ArtistClusterAssignment],
    clusters: list[Cluster],
    labels_left_out: Iterable[str] = (),
    unrelated: frozenset[tuple[int, int]] | set[tuple[int, int]] = frozenset(),
) -> Network:
    """The network of the collection's artists, from what the app knows of them.

    Discogs ties are read from both records: a band is a tie whether the person's record names it or
    the band's record names the person. The artists in the collection are points, and musicians on
    enough of their albums (see musicians_as_points), tied to a band of the collection they are a
    member of as well; a song ties two artists when albums of both
    have it (see collection_songs), a compilation ("Various") tying no one.

    Args:
        artists: All artists.
        albums: All albums.
        artist_records: The cached artist records.
        releases: The cached releases.
        assignments: Each artist's cluster.
        clusters: All clusters.
        labels_left_out: Labels that tie no one.
        unrelated: Pairs the user says are not related, the lower id first.

    Returns:
        The network.
    """
    found = _Ties()
    _tie_from_discogs(found, artists, artist_records)
    for artist_id, others in names_inside(artists, unrelated).items():
        for other in others:
            found.tie(artist_id, other, Tie.BILLING)
    _tie_families(found, artists)
    title_of = _tie_by_songs(found, artists, albums, releases)
    for entry in credited_on_albums(artists, albums, releases):
        found.tie(entry.album_artist_id, entry.artist_id, Tie.CREDIT)
        pair = (min(entry.album_artist_id, entry.artist_id), max(entry.album_artist_id, entry.artist_id))
        found.on_record.setdefault(pair, []).append(entry)
    musicians = _tie_musicians(found, artists, albums, artist_records, releases)
    _tie_musicians_to_bands(found, musicians, artists, artist_records)
    _tie_by_labels(found, artists, albums, releases, labels_left_out)

    counts = Counter(album.artist_id for album in albums)
    cluster_of = {a.artist_id: a.cluster_id for a in assignments}
    shown = shown_names(artists)
    points = tuple(
        Point(artist.id, shown[artist.id], counts[artist.id], cluster_of.get(artist.id))
        for artist in sorted(artists, key=lambda a: a.id)
    )
    return Network(points + musicians, found.links(title_of), tuple((c.id, c.name) for c in in_order(clusters)))


# What a step along a way costs: a song or label shared is a looser tie than a band, a family or
# a name, so a way goes by those where it can.
_STEP = 1


_SONG_STEP = 3


def _steps_along(shown: Network, switched: set[Tie] | frozenset[Tie]) -> dict[int, list[tuple[int, Link, int]]]:
    """Per artist where a tie switched on leads, with that tie and what the step costs."""
    next_to: dict[int, list[tuple[int, Link, int]]] = {}
    for link in shown.links:
        kinds = tuple(tie for tie in link.ties if tie in switched)
        if not kinds:
            continue
        step = replace(
            link,
            ties=kinds,
            songs=link.songs if Tie.SONGS in kinds else (),
            on_record=link.on_record if Tie.CREDIT in kinds or Tie.SESSION in kinds else (),
            labels=link.labels if Tie.LABEL in kinds else (),
        )
        cost = _SONG_STEP if LOOSE_TIES.issuperset(kinds) else _STEP
        next_to.setdefault(link.one, []).append((link.other, step, cost))
        next_to.setdefault(link.other, []).append((link.one, step, cost))
    return next_to


def _shortest_paths(
    next_to: dict[int, list[tuple[int, Link, int]]], start: int, end: int
) -> dict[int, tuple[int, Link] | None]:
    """Per artist reached, the artist and tie it was reached by, the cheapest way first."""
    came_by: dict[int, tuple[int, Link] | None] = {start: None}
    best = {start: (0, 0)}
    queue = [(0, 0, start)]
    while queue:
        cost, steps, artist_id = heapq.heappop(queue)
        if artist_id == end:
            break
        if (cost, steps) > best[artist_id]:
            continue
        for other, link, step_cost in next_to.get(artist_id, ()):
            reached = (cost + step_cost, steps + 1)
            if other not in best or reached < best[other]:
                best[other] = reached
                came_by[other] = (artist_id, link)
                heapq.heappush(queue, (*reached, other))
    return came_by


def way(shown: Network, start: int, end: int, switched: set[Tie] | frozenset[Tie]) -> list[tuple[Point, Link | None]] | None:
    """The shortest way from one artist to another along the ties switched on.

    A step by a song or label alone counts as three, so the way goes by closer ties where it can; of
    two ways as long, the one with fewer steps. A tie on the way names only the kinds that are
    switched on.

    Args:
        shown: The network.
        start: The artist to start from.
        end: The artist to reach.
        switched: The kinds of tie to go along.

    Returns:
        Each artist with the tie that leads to it (none for the first), or None when there is no
        way.
    """
    points = {point.artist_id: point for point in shown.points}
    if start not in points or end not in points:
        return None
    came_by = _shortest_paths(_steps_along(shown, switched), start, end)
    if end not in came_by:
        return None
    found: list[tuple[Point, Link | None]] = []
    artist_id = end
    while came_by[artist_id] is not None:
        before, link = came_by[artist_id]
        found.append((points[artist_id], link))
        artist_id = before
    found.append((points[start], None))
    return found[::-1]


def songs_elsewhere(
    album_id: int, artists: list[Artist], albums: list[Album], releases: list[ReleaseEnrichment]
) -> list[tuple[str, tuple[int, ...]]]:
    """The songs of an album that other albums of the collection have too, in the album's order.

    The other albums can be of any artist, the same one included (a live record, a compilation of
    its own).

    Args:
        album_id: The album.
        artists: All artists.
        albums: All albums.
        releases: The cached releases.

    Returns:
        Each song as its title on this album, with those other albums.
    """
    others: dict[str, list[int]] = {}
    title_here: dict[str, str] = {}
    for key, heard in collection_songs(artists, albums, releases):
        here = [h for h in heard if h.album_id == album_id]
        if not here:
            continue
        title_here.setdefault(key, here[0].title)
        found = others.setdefault(key, [])
        for h in heard:
            if h.album_id != album_id and h.album_id not in found:
                found.append(h.album_id)
    release_id = next((album.release_id for album in albums if album.id == album_id), None)
    tracks = next((r.tracklist or () for r in releases if r.release_id == release_id), ())
    # Where each song first comes on the album.
    position = {song_key(track.title): index for index, track in reversed(list(enumerate(tracks)))}
    return [
        (title_here[key], tuple(found))
        for key, found in sorted(others.items(), key=lambda item: (position.get(item[0], len(tracks)), item[0]))
        if found
    ]
