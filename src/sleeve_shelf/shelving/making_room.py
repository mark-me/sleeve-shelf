"""Application service for making room: a new album at its spot on a full shelf.

A few albums go to the shelves next to it, as a plan to look at before it is carried out.
"""

from dataclasses import dataclass

from sleeve_shelf.domain import Album, Cabinet, Placement, PlacementSource, Shelf, WidthConstants, in_order
from sleeve_shelf.library.taking_part import kept_shelf_ids
from sleeve_shelf.library.versions import save_if_unsaved
from sleeve_shelf.persistence import BrowseQueries, JsonStore
from sleeve_shelf.shelving.moving import ShelfChange
from sleeve_shelf.shelving.places import described_spots
from sleeve_shelf.shelving.placing import ShelvesChanged
from sleeve_shelf.shelving.proposal import mandatory_cabinets, sort_collection
from sleeve_shelf.shelving.spots import Spot, suggested_spots
from sleeve_shelf.sorting.making_room import Push, StandingShelf, count_albums, make_room


@dataclass(frozen=True, slots=True)
class RoomPlan:
    """How to make room for an album at its suggested spot; nothing has changed yet.

    Attributes:
        album_id: The album.
        spot: Its spot.
        pushes: What goes to the shelf next to it, in the order to do it; None when no shelf that
            can be reached has room.
        placements: The layout afterwards, with the album at its spot.
    """

    album_id: int
    spot: Spot
    pushes: list[Push] | None
    placements: list[Placement]

    @property
    def moves(self) -> int:
        """How many albums that stand on a shelf now move."""
        return count_albums(self.pushes or [])

    @property
    def key(self) -> str:
        """What the plan does, in short: to tell whether it is still the one that was shown."""
        steps = [f"{p.from_shelf_id}>{p.to_shelf_id}:{'.'.join(map(str, p.album_ids))}" for p in self.pushes or []]
        return "|".join([f"{self.spot.shelf_id}@{self.spot.suggestion.after_album_id}", *steps])


def plan_room(store: JsonStore, album_id: int, constants: WidthConstants) -> RoomPlan | None:
    """Work out how to make room for an album at its suggested spot, without changing anything.

    Args:
        store: The store of the collection.
        album_id: The album.
        constants: The width figures.

    Returns:
        The plan, or None when the album has no spot or fits there as it is.
    """
    spot = suggested_spots(store, constants).get(album_id)
    if spot is None or spot.room_cm is None or spot.room_cm >= 0:
        return None
    albums = {album.id: album for album in store.load(Album)}

    def width(other: int) -> float:
        album = albums.get(other)
        return (album.width_cm if album else None) or constants.base_per_disc

    placements = store.load(Placement)
    rows: dict[int, list[int]] = {}
    for p in sorted(placements, key=lambda p: (p.shelf_id, p.position)):
        rows.setdefault(p.shelf_id, []).append(p.album_id)
    shelves = [
        StandingShelf(s.id, s.cabinet_id, s.width_cm, tuple((a, width(a)) for a in rows.get(s.id, [])))
        for s in _within_reach(store, spot.shelf_id, rows)
    ]
    at = next(index for index, shelf in enumerate(shelves) if shelf.shelf_id == spot.shelf_id)
    row = rows.get(spot.shelf_id, [])
    after = spot.suggestion.after_album_id
    before = row.index(after) + 1 if after in row else 0
    bound = mandatory_cabinets(store, sort_collection(store))
    pushes = make_room(shelves, at, before, width(album_id), bound)
    return RoomPlan(album_id, spot, pushes, _afterwards(placements, rows, album_id, spot.shelf_id, before, pushes or []))


def _within_reach(store: JsonStore, shelf_id: int, rows: dict[int, list[int]]) -> list[Shelf]:
    """The shelves albums can be passed on along from this one, in walking order.

    A showcase, a cabinet kept outside the sorting and an empty shelf without a width are passed
    by. A shelf without a width that holds albums ends the row: whether it has room is not known,
    and passing it by would change the order.
    """
    kept = kept_shelf_ids(store)
    all_shelves = store.load(Shelf)
    reach: list[Shelf] = []
    for cabinet in in_order(store.load(Cabinet)):
        for shelf in in_order([s for s in all_shelves if s.cabinet_id == cabinet.id]):
            if shelf.id in kept:
                continue
            if shelf.width_cm:
                reach.append(shelf)
            elif rows.get(shelf.id):
                if any(s.id == shelf_id for s in reach):
                    return reach
                reach = []
    return reach


def _afterwards(
    placements: list[Placement], rows: dict[int, list[int]], album_id: int, shelf_id: int, before: int, pushes: list[Push]
) -> list[Placement]:
    """The layout with the album at its spot and the others passed on."""
    row = rows.get(shelf_id, [])
    changed = {shelf_id: [*row[:before], album_id, *row[before:]]}
    for push in pushes:
        source = changed.get(push.from_shelf_id, rows.get(push.from_shelf_id, []))
        target = changed.get(push.to_shelf_id, rows.get(push.to_shelf_id, []))
        moving = list(push.album_ids)
        changed[push.from_shelf_id] = [a for a in source if a not in moving]
        changed[push.to_shelf_id] = moving + target if push.to_start else target + moving
    by_hand = {album_id}.union(*(push.album_ids for push in pushes))
    source_of = {p.album_id: p.source for p in placements}
    return [p for p in placements if p.shelf_id not in changed] + [
        Placement(a, shelf, position, PlacementSource.MANUAL if a in by_hand else source_of[a])
        for shelf, albums in changed.items()
        for position, a in enumerate(albums)
    ]


def carry_out_room(store: JsonStore, album_id: int, constants: WidthConstants, table: int, shown: str) -> None:
    """Make room for the album and stand it at its spot, keeping the layout from before as a version.

    Args:
        store: The store of the collection.
        album_id: The album.
        constants: The width figures.
        table: How many albums may move at most.
        shown: The key of the plan the owner looked at.

    Raises:
        ShelvesChanged: As the shelves stand now that is no longer the plan; nothing was moved.
    """
    with store.together(Placement):
        plan = plan_room(store, album_id, constants)
        if plan is None or plan.pushes is None or plan.moves > table or plan.key != shown:
            raise ShelvesChanged
        save_if_unsaved(store, "before making room")
        store.save(Placement, plan.placements)


def described_room(store: JsonStore, album_id: int, constants: WidthConstants, table: int) -> dict | None:
    """What the screen shows of making room for an album.

    Args:
        store: The store of the collection.
        album_id: The album.
        constants: The width figures.
        table: How many albums may move at most: a table full.

    Returns:
        The plan with names rather than ids, or None when there is no room to make.
    """
    plan = plan_room(store, album_id, constants)
    if plan is None:
        return None
    pushes = plan.pushes if plan.pushes is not None and plan.moves <= table else []
    changes = _changes(store, plan, constants) if pushes else []
    names = {change.shelf_id: change.name for change in changes}
    rows = BrowseQueries(store).albums({album_id}.union(*(push.album_ids for push in pushes)))
    return {
        "album": rows.get(album_id),
        "spot": described_spots(store).get(album_id),
        "possible": bool(pushes),
        "moves": plan.moves,
        "table": table,
        "steps": [
            {
                "from": names[push.from_shelf_id],
                "to": names[push.to_shelf_id],
                "to_start": push.to_start,
                "albums": [rows[a] for a in push.album_ids if a in rows],
            }
            for push in pushes
        ],
        "changes": changes,
        "estimated": not plan.spot.width_measured or any(not change.width_measured for change in changes),
        "key": plan.key,
    }


def _changes(store: JsonStore, plan: RoomPlan, constants: WidthConstants) -> list[ShelfChange]:
    """The shelves whose albums change, in walking order, with how full they get."""
    widths = {album.id: album.width_cm or constants.base_per_disc for album in store.load(Album)}
    touched = {plan.spot.shelf_id}.union(*({p.from_shelf_id, p.to_shelf_id} for p in plan.pushes or []))
    before = [p.shelf_id for p in store.load(Placement)]
    after: dict[int, list[int]] = {}
    for p in plan.placements:
        after.setdefault(p.shelf_id, []).append(p.album_id)
    shelves = store.load(Shelf)
    return [
        ShelfChange(
            shelf.id,
            cabinet.id,
            f"{cabinet.name} › {shelf.name}",
            before.count(shelf.id),
            len(after.get(shelf.id, [])),
            sum(widths.get(a, constants.base_per_disc) for a in after.get(shelf.id, [])),
            shelf.width_cm,
            shelf.width_measured,
        )
        for cabinet in in_order(store.load(Cabinet))
        for shelf in in_order([s for s in shelves if s.cabinet_id == cabinet.id])
        if shelf.id in touched
    ]
