"""Layout: the shelves at a glance, adjustable by dragging albums between and within them."""

from itertools import groupby

from flask import Blueprint, abort, jsonify, redirect, render_template, request, url_for

from sleeve_shelf.domain import Cabinet, Placement, ProposedPlacement, Shelf, in_order
from sleeve_shelf.persistence import AlbumRow, BrowseQueries
from sleeve_shelf.shelving.placing import ShelvesChanged, contents_before, move_albums, rearrange_shelves
from sleeve_shelf.config import load_settings
from sleeve_shelf.shelving.at_a_glance import at_a_glance
from sleeve_shelf.shelving.dragging import (
    Level,
    drag_groups,
    drag_in_proposal,
    keep_cluster_order,
    levels,
    put_back,
    rule_target,
    rule_to_ask,
)
from sleeve_shelf.shelving.proposal import has_proposal
from sleeve_shelf.web.context import get_store, shelf_fill

blueprint = Blueprint("layout", __name__, url_prefix="/layout")

# The tray of albums that stand on no shelf is addressed as shelf 0.
TRAY = 0


def _entity(store) -> tuple[type[Placement], str | None]:
    """Which layout is shown and edited: the proposal when asked for and present.

    A change meant for a proposal that was accepted or discarded meanwhile is refused rather
    than made to the shelves: the page then says it could not be saved.
    """
    if request.values.get("layout") == "proposal":
        if has_proposal(store):
            return ProposedPlacement, "proposal"
        if request.method == "POST":
            abort(409)
    return Placement, None


def _level(layout: str | None) -> Level:
    """The level to drag at, as asked for: an artist unless another level is offered and chosen."""
    try:
        level = Level(request.args.get("level", Level.ARTIST))
    except ValueError:
        return Level.ARTIST
    return level if level in levels(layout is not None) else Level.ARTIST


def _blocks(rows: list[AlbumRow], level: Level = Level.ARTIST, groups: dict | None = None) -> list[dict]:
    """Neighbouring albums shown and dragged as one block: of one artist, family or cluster.

    At the album level each album is a block of its own. A block of a family or cluster drags the
    whole of it along, wherever its other albums stand (see drag_groups).
    """
    group_of = (groups or {}).get("group_of") or {}
    whole = (groups or {}).get("whole") or {}

    def key(row: AlbumRow):
        if level is Level.ALBUM:
            return row.album_id
        if group_of:
            return group_of.get(row.album_id, (None, None, None))
        return row.artist_id, row.artist

    blocks = []
    for found, group in groupby(rows, key=key):
        albums = list(group)
        block = {
            "artist": albums[0].artist,
            "artist_id": albums[0].artist_id,
            "cluster": albums[0].cluster,
            "era_band": albums[0].era_band,
            "albums": albums,
        }
        if group_of and level is not Level.ALBUM:
            group_key, name, rule = found
            everything = whole.get(group_key) or []
            # A part on a showcase, or on no shelf, is dragged on its own: it is not in the row.
            block.update(
                group=group_key,
                name=name,
                rule=rule,
                whole=everything if albums[0].album_id in everything else [a.album_id for a in albums],
            )
        blocks.append(block)
    return blocks


@blueprint.get("/")
def index():
    """The Layout screen: the shelves of one room, as blocks to drag."""
    store = get_store()
    entity, layout = _entity(store)
    level = _level(layout)
    groups = drag_groups(store, level) if layout else None
    queries = BrowseQueries(store, entity)
    fill = queries.shelf_fill()
    on_shelf = queries.by_shelf()
    shelves = store.load(Shelf)
    all_cabinets = in_order(store.load(Cabinet))
    # One tab per room, in the order the rooms first occur; no tabs while there is only one.
    rooms = list(dict.fromkeys(cabinet.location or "" for cabinet in all_cabinets))
    room = request.args.get("room", rooms[0] if rooms else "")
    if room not in rooms:
        room = rooms[0] if rooms else ""
    cabinets = [
        {
            "cabinet": cabinet,
            "shelves": [
                {
                    "shelf": shelf,
                    **shelf_fill(fill, shelf.id),
                    "blocks": _blocks(on_shelf.get(shelf.id, []), level, groups),
                }
                for shelf in in_order([s for s in shelves if s.cabinet_id == cabinet.id])
            ],
        }
        for cabinet in all_cabinets
        if (cabinet.location or "") == room
    ]
    tray = [row for row in queries.unplaced() if row.is_lp]
    # Every shelf of every room, to send a block to without dragging it there.
    destinations = [
        {
            "cabinet": cabinet,
            "room": cabinet.location or "",
            "shelves": [
                {
                    "shelf": shelf,
                    **shelf_fill(fill, shelf.id),
                }
                for shelf in in_order([s for s in shelves if s.cabinet_id == cabinet.id])
            ],
        }
        for cabinet in all_cabinets
    ]
    return render_template(
        "layout/index.html",
        cabinets=cabinets,
        destinations=[entry for entry in destinations if entry["shelves"]],
        # On no shelf the albums are no family's or cluster's run: they are dragged by artist.
        tray=_blocks(
            sorted(tray, key=lambda row: (row.artist.casefold(), row.year or 9999)),
            Level.ALBUM if level is Level.ALBUM else Level.ARTIST,
        ),
        layout=layout,
        level=level,
        # Left out of the addresses when it is the usual one.
        level_arg=None if level is Level.ARTIST else str(level),
        levels=levels(layout is not None),
        has_proposal=has_proposal(store),
        rooms=rooms if len(rooms) > 1 else [],
        room=room,
        glance=at_a_glance(store, load_settings(store.data_dir).width_constants, entity),
    )


@blueprint.get("/glance")
def glance():
    """All cabinets at a glance, alone: the page fetches it anew after every move."""
    store = get_store()
    entity, layout = _entity(store)
    return render_template(
        "layout/_at_a_glance.html",
        glance=at_a_glance(store, load_settings(store.data_dir).width_constants, entity),
        layout=layout,
    )


@blueprint.get("/go")
def go():
    """Go to cabinet…: to a cabinet, on the tab of its room, or to the albums on no shelf.

    The page itself goes nowhere the list names; the address is made here.
    """
    store = get_store()
    _, layout = _entity(store)
    to = request.args.get("to", "")
    level = request.args.get("level") or None
    if to == "tray":
        return redirect(url_for("layout.index", layout=layout, room=request.args.get("room") or None, level=level) + "#tray")
    cabinet = next((c for c in store.load(Cabinet) if to.isdigit() and c.id == int(to)), None)
    if cabinet is None:
        return redirect(url_for("layout.index", layout=layout, room=request.args.get("room") or None, level=level))
    return redirect(url_for("layout.index", layout=layout, room=cabinet.location or None, level=level) + f"#cabinet-{cabinet.id}")


@blueprint.post("/send")
def send():
    """Stand albums at the end of a shelf, in the order given: {albums: [ids], shelf: id}.

    For a move without dragging: the exact spot is then set by dragging within the shelf. Shelf 0 is
    the tray, which takes the albums off their shelf.
    """
    store = get_store()
    entity, _layout = _entity(store)
    payload = request.get_json(silent=True) or {}
    try:
        moving = [int(album_id) for album_id in payload.get("albums") or []]
        target = int(payload.get("shelf"))
    except (TypeError, ValueError):
        return jsonify(error="Albums and the shelf are given by number."), 400
    if not moving:
        return _changed()
    undo = _undo(store, [] if target == TRAY else [target], moving, entity)
    try:
        touched = move_albums(store, moving, None if target == TRAY else target, entity)
    except ShelvesChanged:
        return _changed()
    room = None
    if target != TRAY:
        # The room the shelf is in, for a jump to a shelf that is on another tab.
        cabinet_id = next(shelf.cabinet_id for shelf in store.load(Shelf) if shelf.id == target)
        room = next(c.location for c in store.load(Cabinet) if c.id == cabinet_id) or ""
    return _filled(store, entity, touched, room=room, undo=undo)


@blueprint.post("/move")
def move():
    """Take the new contents of the shelves a drag touched: {shelf id: [album ids in order]}."""
    store = get_store()
    entity, _layout = _entity(store)
    payload = (request.get_json(silent=True) or {}).get("shelves")
    if not isinstance(payload, dict):
        return jsonify(error="No shelves given."), 400
    try:
        contents = {int(shelf_id): [int(a) for a in album_ids] for shelf_id, album_ids in payload.items()}
    except (TypeError, ValueError):
        return jsonify(error="Shelves and albums are given by number."), 400
    tray = contents.pop(TRAY, [])
    moving = [album_id for album_ids in contents.values() for album_id in album_ids] + tray
    undo = _undo(store, contents, moving, entity)
    try:
        rearrange_shelves(store, contents, tray, entity)
    except ShelvesChanged:
        return _changed()
    return _filled(store, entity, contents, undo=undo)


@blueprint.post("/drag")
def drag():
    """A drag in the proposal, what stands behind moving on: {albums, shelf, following, rule}.

    The albums are dropped on the shelf (0: on no shelf) before the first of those that followed
    them there. A family or cluster dragged out of the cabinet its rule binds it to is answered
    first with the question whether the rule moves along; the drag is then sent again with
    rule_moves true or false.
    """
    store = get_store()
    entity, _layout = _entity(store)
    if entity is not ProposedPlacement:
        abort(409)
    payload = request.get_json(silent=True) or {}
    try:
        moving = [int(album_id) for album_id in payload.get("albums") or []]
        shelf = int(payload.get("shelf"))
        following = [int(album_id) for album_id in payload.get("following") or []]
    except (TypeError, ValueError):
        return jsonify(error="Albums and the shelf are given by number."), 400
    target = rule_target(payload.get("rule"))
    shelf_id = None if shelf == TRAY else shelf
    if "rule_moves" not in payload and (question := rule_to_ask(store, target, shelf_id)):
        return jsonify(ask=question)
    try:
        done = drag_in_proposal(store, moving, shelf_id, following, target, bool(payload.get("rule_moves")))
    except ShelvesChanged:
        return _changed()
    return jsonify(done)


@blueprint.post("/put-back")
def put_back_drag():
    """Undo a drag in the proposal: {shelves: {id: [album ids]}, off_shelf: [ids], rule}."""
    store = get_store()
    payload = request.get_json(silent=True) or {}
    try:
        contents = {int(shelf_id): [int(a) for a in ids] for shelf_id, ids in (payload.get("shelves") or {}).items()}
        off_shelf = [int(album_id) for album_id in payload.get("off_shelf") or []]
    except (AttributeError, TypeError, ValueError):
        return jsonify(error="Shelves and albums are given by number."), 400
    rule = payload.get("rule")
    try:
        put_back(store, contents, off_shelf, rule if isinstance(rule, dict) else None)
    except ShelvesChanged:
        return _changed()
    return jsonify(done=True)


@blueprint.post("/cluster-order")
def cluster_order():
    """Make the order the clusters stand in in the proposal their order for good."""
    store = get_store()
    try:
        keep_cluster_order(store)
    except ShelvesChanged:
        return _changed()
    return jsonify(done=True)


def _undo(store, shelf_ids, album_ids, entity) -> dict[str, list[int]]:
    """What to send to /move to put a move back: the shelves as they stand, and the tray."""
    contents, off_shelf = contents_before(store, shelf_ids, album_ids, entity)
    return {str(shelf_id): albums for shelf_id, albums in {**contents, TRAY: off_shelf}.items()}


def _changed():
    return jsonify(error="The shelves have changed; reload the page."), 409


def _filled(store, entity, shelf_ids, **extra):
    """The answer to a move: how full each shelf it touched now is."""
    fill = BrowseQueries(store, entity).shelf_fill()
    return jsonify(
        shelves={str(shelf_id): shelf_fill(fill, shelf_id, digits=1) for shelf_id in shelf_ids},
        **extra,
    )
