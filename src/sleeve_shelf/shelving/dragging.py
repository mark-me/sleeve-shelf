"""Dragging on Layout: the levels to drag at, and a drag in the proposal that moves the rest on.

On the shelves as they are, a drag changes only the shelves it touches (see placing). In the
proposal a drag works along the whole row instead: the block is taken out where it stood and put
in where it was dropped, and what stands behind moves on along the shelves of all cabinets, by
width, as a proposal fills them. What runs off the last shelf is left without a place.
"""

from enum import StrEnum

from sleeve_shelf.config import load_settings
from sleeve_shelf.domain import (
    Album,
    AliasGroup,
    Artist,
    Cabinet,
    Cluster,
    LocationRule,
    LocationRuleTarget,
    PlacementSource,
    ProposedPlacement,
    Shelf,
    clusters_in_order,
)
from sleeve_shelf.library.taking_part import usable_shelves
from sleeve_shelf.persistence import JsonStore
from sleeve_shelf.shelving.at_a_glance import cluster_of_each_artist
from sleeve_shelf.shelving.placing import ShelvesChanged, contents_before, proposal_edit, rearrange_shelves
from sleeve_shelf.sorting.order import cluster_order_from_layout
from sleeve_shelf.sorting.placement import place


class Level(StrEnum):
    """What a block on Layout holds: one album, an artist, a family or a cluster."""

    ALBUM = "album"
    ARTIST = "artist"
    FAMILY = "family"
    CLUSTER = "cluster"


# On the shelves as they are, dragging a family or a cluster would mean moving hundreds of records
# by hand: that is what a proposal and Reorganise are for.
ON_THE_SHELVES = (Level.ALBUM, Level.ARTIST)
IN_THE_PROPOSAL = tuple(Level)


def levels(in_proposal: bool) -> tuple[Level, ...]:
    """The levels Layout offers to drag at.

    Args:
        in_proposal: Whether the proposal is shown, rather than the shelves as they are.

    Returns:
        The levels, smallest first.
    """
    return IN_THE_PROPOSAL if in_proposal else ON_THE_SHELVES


def drag_groups(store: JsonStore, level: Level) -> dict:
    """Which family or cluster each album belongs to, and what the whole of each holds.

    A family or cluster runs on across shelves, and a block of it is dragged whole: wherever a part
    of it stands, the drag takes all of it along. The whole counts only what stands on the shelves a
    proposal fills, in their order; what stands on a showcase or in a cabinet kept outside the
    sorting stays there.

    Args:
        store: The store of the collection.
        level: The family or cluster level; at the others an album or artist is its own group.

    Returns:
        group_of: per album id its group as (key, name, rule target), the target written as
            "type:id" for the location rule that binds the group, or None; and whole: per key the
            album ids of the group in shelf order.
    """
    if level not in (Level.FAMILY, Level.CLUSTER) or not store.exists(Album):
        return {"group_of": {}, "whole": {}}
    artist_of = {album.id: album.artist_id for album in store.load(Album)}
    artists = {artist.id: artist for artist in store.load(Artist)}
    if level is Level.FAMILY:
        labels = {group.id: group.label for group in store.load(AliasGroup)}

        def group(artist_id: int) -> tuple[str, str | None, str | None]:
            artist = artists.get(artist_id)
            if artist is None or artist.alias_group_id is None:
                return f"artist-{artist_id}", artist.name if artist else None, None
            family = artist.alias_group_id
            return f"family-{family}", labels.get(family), f"{LocationRuleTarget.ALIAS_GROUP}:{family}"
    else:
        names = {cluster.id: cluster.name for cluster in store.load(Cluster)}
        cluster_of = cluster_of_each_artist(store)

        def group(artist_id: int) -> tuple[str, str | None, str | None]:
            cluster = cluster_of.get(artist_id)
            if cluster is None:
                return "cluster-none", None, None
            return f"cluster-{cluster}", names.get(cluster), f"{LocationRuleTarget.CLUSTER}:{cluster}"

    group_of = {album_id: group(artist_id) for album_id, artist_id in artist_of.items()}
    whole: dict[str, list[int]] = {}
    if store.exists(ProposedPlacement):
        for placement in _row(store, store.load(ProposedPlacement)):
            whole.setdefault(group_of[placement.album_id][0], []).append(placement.album_id)
    return {"group_of": group_of, "whole": whole}


def _row(store: JsonStore, placements: list[ProposedPlacement]) -> list[ProposedPlacement]:
    """The placements on the shelves a proposal fills, in walking order."""
    walk = {shelf.id: index for index, shelf in enumerate(usable_shelves(store)[0])}
    return sorted(
        (p for p in placements if p.shelf_id in walk),
        key=lambda p: (walk[p.shelf_id], p.position),
    )


def rule_target(text: str | None) -> tuple[LocationRuleTarget, int] | None:
    """Read a location rule's target as drag_groups writes it ("cluster:7").

    Args:
        text: The target, or None.

    Returns:
        The kind of target and its id, or None when there is none or it can't be read.
    """
    kind, _, number = (text or "").partition(":")
    if kind not in (LocationRuleTarget.ALIAS_GROUP, LocationRuleTarget.CLUSTER) or not number.isdigit():
        return None
    return LocationRuleTarget(kind), int(number)


def rule_to_ask(
    store: JsonStore, target: tuple[LocationRuleTarget, int] | None, shelf_id: int | None
) -> dict | None:
    """Whether a drag takes a family or cluster out of the cabinet a rule binds it to.

    Args:
        store: The store of the collection.
        target: The family or cluster dragged, as rule_target reads it.
        shelf_id: The shelf it is dropped on; None for no shelf.

    Returns:
        The cabinet the rule names and the one dropped in, by name, to ask whether the rule moves
        along; None when there is nothing to ask.
    """
    if target is None or shelf_id is None:
        return None
    rule = next(
        (r for r in store.load(LocationRule) if (r.target_type, r.target_id) == target), None
    )
    shelf = next((s for s in store.load(Shelf) if s.id == shelf_id), None)
    if rule is None or shelf is None or shelf.cabinet_id == rule.cabinet_id:
        return None
    names = {cabinet.id: cabinet.name for cabinet in store.load(Cabinet)}
    return {"from": names.get(rule.cabinet_id, ""), "to": names.get(shelf.cabinet_id, "")}


def drag_in_proposal(
    store: JsonStore,
    album_ids: list[int],
    shelf_id: int | None,
    following: list[int] = (),
    target: tuple[LocationRuleTarget, int] | None = None,
    rule_moves: bool = False,
) -> dict:
    """Stand albums elsewhere in the proposal, what stands behind moving on along all cabinets.

    The albums are taken out of the row the proposal fills and put in again before the first of
    those that followed them where they were dropped. The row is then filled out over the shelves
    by width, as a proposal fills them, with as many albums as possible staying on their shelf:
    what runs off the last shelf is left without a place. A showcase, a cabinet kept outside the
    sorting and a shelf without a width take what is dropped on them as it is, without moving
    anything on.

    Args:
        store: The store of the collection.
        album_ids: The albums dragged, in their order.
        shelf_id: The shelf they are dropped on; None takes them off the shelves.
        following: The albums that stood after them on that shelf when they were dropped.
        target: The family or cluster dragged, when it is one (see rule_target).
        rule_moves: Whether the location rule that binds it moves along to the new cabinet.

    Returns:
        left_out: how many albums the drag left without a place; and undo: what put_back takes
        to put everything back (shelves, the albums that stood on none, and the rule as it was).

    Raises:
        ShelvesChanged: An album is named twice or is not there, or the shelf is not there.
        ProposalGone: The proposal was accepted or discarded meanwhile.
    """
    with proposal_edit(store):
        shelves = {shelf.id: shelf for shelf in store.load(Shelf)}
        if (
            not album_ids
            or len(album_ids) != len(set(album_ids))
            or not set(album_ids) <= {album.id for album in store.load(Album)}
            or (shelf_id is not None and shelf_id not in shelves)
        ):
            raise ShelvesChanged
        with store.together(ProposedPlacement, LocationRule):
            contents, off_shelf = contents_before(store, shelves, album_ids, ProposedPlacement)
            rule = _move_rule(store, target, shelves[shelf_id].cabinet_id) if rule_moves and shelf_id else None
            placed_before = {p.album_id for p in store.load(ProposedPlacement)}
            placed = _dragged(store, album_ids, shelf_id, following)
            store.save(ProposedPlacement, placed)
    now = {p.album_id for p in placed}
    return {
        "left_out": len((placed_before | set(album_ids if shelf_id else ())) - now),
        "undo": {
            "shelves": {str(shelf): albums for shelf, albums in contents.items()},
            "off_shelf": off_shelf,
            "rule": rule,
        },
    }


def _move_rule(store: JsonStore, target: tuple[LocationRuleTarget, int] | None, cabinet_id: int) -> dict | None:
    """Point the rule of a family or cluster at another cabinet; returns the rule as it was."""
    rules = store.load(LocationRule)
    rule = next((r for r in rules if target and (r.target_type, r.target_id) == target), None)
    if rule is None or rule.cabinet_id == cabinet_id:
        return None
    was = {
        "id": rule.id,
        "target_type": str(rule.target_type),
        "target_id": rule.target_id,
        "cabinet_id": rule.cabinet_id,
        "note": rule.note,
    }
    rule.cabinet_id = cabinet_id
    store.save(LocationRule, rules)
    return was


def _dragged(
    store: JsonStore, album_ids: list[int], shelf_id: int | None, following: list[int]
) -> list[ProposedPlacement]:
    """The proposal with the albums stood where they were dropped, and the row filled out again."""
    moving = set(album_ids)
    placements = [p for p in store.load(ProposedPlacement) if p.album_id not in moving]
    usable = usable_shelves(store)[0]
    walk = {shelf.id: index for index, shelf in enumerate(usable)}
    row = _row(store, placements)
    aside = [p for p in placements if p.shelf_id not in walk]
    if shelf_id is not None and shelf_id not in walk:
        # A shelf the proposal does not fill takes the albums just where they were dropped.
        aside = _dropped_on(aside, album_ids, shelf_id, following)
    order = [p.album_id for p in row]
    if shelf_id in walk:
        on_shelf = {p.album_id for p in row if p.shelf_id == shelf_id}
        anchor = next((album_id for album_id in following if album_id in on_shelf), None)
        at = order.index(anchor) if anchor is not None else sum(1 for p in row if walk[p.shelf_id] <= walk[shelf_id])
        order[at:at] = album_ids
    standing = {p.album_id: p.shelf_id for p in row} | dict.fromkeys(album_ids if shelf_id in walk else (), shelf_id)
    source = {p.album_id: p.source for p in row}
    return [
        ProposedPlacement(spot.album_id, spot.shelf_id, spot.position, source.get(spot.album_id, PlacementSource.MANUAL))
        for spot in _fill(store, order, standing, usable, moving, shelf_id)
    ] + aside


def _dropped_on(
    aside: list[ProposedPlacement], album_ids: list[int], shelf_id: int, following: list[int]
) -> list[ProposedPlacement]:
    """The placements off the row, with the albums put on a shelf the proposal does not fill."""
    there = [p.album_id for p in sorted(aside, key=lambda p: p.position) if p.shelf_id == shelf_id]
    anchor = next((album_id for album_id in following if album_id in there), None)
    at = there.index(anchor) if anchor is not None else len(there)
    there[at:at] = album_ids
    source = {p.album_id: p.source for p in aside}
    return [p for p in aside if p.shelf_id != shelf_id] + [
        ProposedPlacement(album_id, shelf_id, position, source.get(album_id, PlacementSource.MANUAL))
        for position, album_id in enumerate(there)
    ]


def _fill(store: JsonStore, order: list[int], standing: dict[int, int], usable: list[Shelf], moving: set[int], shelf_id):
    """Fill the shelves with the row as a proposal does, keeping the cabinets rules bind to.

    An album bound to a cabinet by a rule stays bound while it stands in it; one the owner dragged
    out of it moves on with the rest, until the next proposal puts it back. A cabinet a rule fills
    holds only what is bound to it, so an album dropped in it stays there too.
    """
    settings = load_settings(store.data_dir)
    base = settings.width_constants.base_per_disc
    widths = {album.id: album.width_cm or base for album in store.load(Album)}
    cabinet_of = {shelf.id: shelf.cabinet_id for shelf in store.load(Shelf)}
    bound = _bound_cabinets(store)
    ruled = {
        cabinet_of[standing[album_id]]
        for album_id in order
        if album_id not in moving and bound.get(album_id) == cabinet_of[standing[album_id]]
    }
    target = cabinet_of.get(shelf_id)

    def cabinet(album_id: int) -> int | None:
        if album_id in moving:
            return target if target in ruled or bound.get(album_id) == target else None
        here = cabinet_of[standing[album_id]]
        return here if here in ruled else None

    share = (100 - settings.shelf_room_percent) / 100
    spots, _left_out = place(
        [(album_id, widths[album_id], cabinet(album_id)) for album_id in order],
        [(shelf.id, shelf.cabinet_id, shelf.width_cm * share) for shelf in usable],
        standing,
    )
    return spots


def _bound_cabinets(store: JsonStore) -> dict[int, int]:
    """The cabinet a location rule binds each album to: its own, its artist's, family's, cluster's."""
    rules = {(rule.target_type, rule.target_id): rule.cabinet_id for rule in store.load(LocationRule)}
    if not rules:
        return {}
    artists = {artist.id: artist for artist in store.load(Artist)}
    cluster_of = cluster_of_each_artist(store)
    bound = {}
    for album in store.load(Album):
        artist = artists.get(album.artist_id)
        for target in (
            (LocationRuleTarget.ALBUM, album.id),
            (LocationRuleTarget.ARTIST, album.artist_id),
            (LocationRuleTarget.ALIAS_GROUP, artist.alias_group_id if artist else None),
            (LocationRuleTarget.CLUSTER, cluster_of.get(album.artist_id)),
        ):
            if target in rules:
                bound[album.id] = rules[target]
                break
    return bound


def put_back(
    store: JsonStore, contents: dict[int, list[int]], off_shelf: list[int], rule: dict | None = None
) -> None:
    """Undo a drag in the proposal: the shelves as they were, and a rule that moved along.

    Args:
        store: The store of the collection.
        contents: Per shelf its albums in order, as drag_in_proposal gave them.
        off_shelf: The albums that stood on no shelf.
        rule: The location rule as it was before it moved along, as drag_in_proposal gave it.

    Raises:
        ShelvesChanged: The proposal is not as the drag left it, or the rule can't be read.
        ProposalGone: The proposal was accepted or discarded meanwhile.
    """
    with proposal_edit(store), store.together(ProposedPlacement, LocationRule):
        rearrange_shelves(store, contents, off_shelf, ProposedPlacement)
        if rule:
            _restore_rule(store, rule)


def _restore_rule(store: JsonStore, rule: dict) -> None:
    try:
        restored = LocationRule(
            int(rule["id"]),
            LocationRuleTarget(rule["target_type"]),
            int(rule["target_id"]),
            int(rule["cabinet_id"]),
            str(rule.get("note") or ""),
        )
    except (KeyError, TypeError, ValueError) as error:
        raise ShelvesChanged from error
    if restored.cabinet_id not in {cabinet.id for cabinet in store.load(Cabinet)}:
        raise ShelvesChanged
    rules = [
        r
        for r in store.load(LocationRule)
        if (r.target_type, r.target_id) != (restored.target_type, restored.target_id) and r.id != restored.id
    ]
    store.save(LocationRule, [*rules, restored])


def keep_cluster_order(store: JsonStore) -> None:
    """Make the order the clusters stand in in the proposal their order for good.

    A cluster counts where its longest run starts; one the proposal does not place keeps its place
    after those it does, in the order it had.

    Args:
        store: The store of the collection.
    """
    with proposal_edit(store):
        artist_of = {album.id: album.artist_id for album in store.load(Album)}
        cluster_of = cluster_of_each_artist(store)
        layout = [cluster_of.get(artist_of.get(p.album_id)) for p in _row(store, store.load(ProposedPlacement))]
        clusters = clusters_in_order(store.load(Cluster))
        seen = cluster_order_from_layout(layout)
        rank = {cluster_id: index for index, cluster_id in enumerate(seen)}
        ordered = sorted(
            clusters,
            key=lambda cluster: (cluster.id not in rank, rank.get(cluster.id, 0)),
        )
        for position, cluster in enumerate(ordered):
            cluster.position = position
        store.save(Cluster, ordered)
