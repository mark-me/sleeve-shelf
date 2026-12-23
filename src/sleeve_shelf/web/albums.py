"""Albums: the page of one album, moving it, and the real width of box sets and bundles."""

from flask import (
    Blueprint,
    abort,
    current_app,
    jsonify,
    redirect,
    render_template,
    request,
    send_from_directory,
    url_for,
)
from flask_babel import gettext as _

from sleeve_shelf.insights.collection_stats import AlbumFigures, album_figures
from sleeve_shelf.config import load_settings
from sleeve_shelf.domain import (
    Album,
    Artist,
    find_by_id,
)
from sleeve_shelf.ingestion.deezer import DeezerClient
from sleeve_shelf.ingestion.discogs_api import DiscogsClient
from sleeve_shelf.fetching.listening import listening, turn_down
from sleeve_shelf.insights.connections import album_songs_elsewhere
from sleeve_shelf.persistence import BrowseQueries
from sleeve_shelf.shelving.making_room import carry_out_room, described_room
from sleeve_shelf.shelving.placing import ShelvesChanged
from sleeve_shelf.shelving.spots import place_at_spot, place_in_cluster
from sleeve_shelf.library.albums import (
    OWN_COVER_DIR,
    album_details,
    discogs_year,
    remove_own_cover,
    set_original_year,
    set_own_cover,
)
from sleeve_shelf.library.full_shelves import FiguresChanged, accept_figures, described_figures
from sleeve_shelf.library.taking_part import albums_taking_part
from sleeve_shelf.web.context import get_store, parse_number, parse_year
from sleeve_shelf.web.login import is_owner, visitor_may_listen
from sleeve_shelf.shelving.places import described_other_spots, described_rules, described_spots
from sleeve_shelf.library.widths import set_measured_width

blueprint = Blueprint("albums", __name__, url_prefix="/albums")


@blueprint.get("/<int:album_id>")
def detail(album_id: int):
    """An album's page, on the tab asked for.

    Args:
        album_id: The album.
    """
    store = get_store()
    album = find_by_id(store.load(Album), album_id)
    if album is None:
        abort(404)
    # What the album is comes first, then what the collection says about it; what can be changed
    # about it is the owner's, a tab further.
    owner = is_owner()
    error = request.args.get("error")
    tab = request.args.get("tab")
    if tab != "statistics":
        tab = "manage" if owner and (error or tab == "manage") else "album"
    # The same songs on other albums of the collection, each album with where it stands.
    elsewhere = album_songs_elsewhere(store, album_id) if tab == "album" else []
    figures = album_figures(store, album_id) if tab == "statistics" else None
    rows = BrowseQueries(store).albums(_albums_named(figures, elsewhere))
    elsewhere = [(title, [rows[i] for i in others if i in rows]) for title, others in elsewhere]
    # An album waiting for a place is the owner's to place, on Manage; a visitor reads it here.
    details = album_details(store, album, with_contents=tab == "album")
    before, after = BrowseQueries(store).neighbours(album_id)
    return render_template(
        "albums/detail.html",
        tab=tab,
        figures=figures,
        places=rows,
        before=before,
        after=after,
        **details,
        album=album,
        elsewhere=elsewhere,
        attention=owner and details["takes_part"] and not details["is_placed"],
        spot=(spot := described_spots(store).get(album_id) if not details["is_placed"] and tab == ("manage" if owner else "album") else None),
        other_spots=described_other_spots(store, album_id) if owner and spot and spot["cluster_proposed"] else [],
        placed=request.args.get("placed"),
        rules=described_rules(store, album.artist_id, album_id) if tab == "manage" else [],
        discogs_year=discogs_year(store, album) if tab == "manage" else None,
        moved=request.args.get("moved"),
        error=error,
    )


def _albums_named(figures: AlbumFigures | None, elsewhere: list[tuple[str, tuple[int, ...]]]) -> set[int]:
    """The other albums an album's page names."""
    named = {album_id for _, others in elsewhere for album_id in others}
    if figures is not None:
        named |= {figures.earlier, figures.later, *figures.same_year, *(album_id for album_id, _ in figures.alike)}
    return named - {None}


@blueprint.post("/<int:album_id>/year")
def set_year(album_id: int):
    """Confirm an album's original year, or go back to the one from Discogs.

    Args:
        album_id: The album.
    """
    text = request.form.get("original_year", "").strip()
    year = parse_year(text)
    error = None
    if text and year is None:
        error = _("The original year has to be a year, like 1969.")
    else:
        set_original_year(get_store(), album_id, year)
    return redirect(url_for("albums.detail", album_id=album_id, tab="manage", error=error))


@blueprint.get("/covers/<name>")
def own_cover(name: str):
    """A cover the user added; its name changes with its contents, so it can be cached for long.

    Args:
        name: The file.
    """
    return send_from_directory(current_app.config["DATA_DIR"] / OWN_COVER_DIR, name, max_age=365 * 24 * 60 * 60)


@blueprint.post("/<int:album_id>/cover")
def upload_cover(album_id: int):
    """Keep a cover the user uploaded of an album.

    Args:
        album_id: The album.
    """
    file = request.files.get("cover")
    data = file.read() if file is not None and file.filename else b""
    error = None
    if not data:
        error = _("Choose an image to upload.")
    elif not set_own_cover(get_store(), album_id, data):
        error = _("That file is not a JPEG, PNG, GIF or WebP image of at most 5 MB.")
    return redirect(url_for("albums.detail", album_id=album_id, tab="manage", error=error))


@blueprint.post("/<int:album_id>/cover/remove")
def delete_cover(album_id: int):
    """Take the user's own cover of an album away.

    Args:
        album_id: The album.
    """
    remove_own_cover(get_store(), album_id)
    return redirect(url_for("albums.detail", album_id=album_id, tab="manage"))


@blueprint.get("/<int:album_id>/listen")
def listen(album_id: int):
    """The album's previews and videos, as a part the album's page loads after it is shown.

    The page itself never waits for Deezer or Discogs.

    Args:
        album_id: The album.
    """
    store = get_store()
    if not visitor_may_listen():
        return render_template("albums/_listen.html", album_id=album_id, listening=None), 429
    deezer = current_app.config.get("DEEZER_CLIENT_FACTORY", DeezerClient)()
    # Discogs answers a few lookups without a token too, at a lower rate.
    token = load_settings(current_app.config["DATA_DIR"]).discogs_token or ""
    discogs = current_app.config.get("DISCOGS_CLIENT_FACTORY", DiscogsClient)(token)
    found = listening(store, album_id, deezer, discogs)
    if found is None:
        abort(404)
    return render_template("albums/_listen.html", album_id=album_id, listening=found)


@blueprint.get("/<int:album_id>/previews")
def previews(album_id: int):
    """The album's previews from Deezer, for the play button in Browse.

    Discogs is not asked: its videos are for the album's page, and a shelf full of buttons should
    not wait on it.

    Args:
        album_id: The album.
    """
    if not visitor_may_listen():
        return jsonify(album=None, tracks=[], unreachable=False, busy=True), 429
    deezer = current_app.config.get("DEEZER_CLIENT_FACTORY", DeezerClient)()
    found = listening(get_store(), album_id, deezer, None)
    if found is None:
        abort(404)
    return jsonify(
        album=found.album.title if found.album else None,
        tracks=[{"title": t.title, "preview": t.preview} for t in found.tracks if t.preview],
        unreachable=found.unreachable,
    )


@blueprint.post("/<int:album_id>/listen/not-this")
def listen_not_this(album_id: int):
    """The album Deezer gave is another one: leave it out for this album.

    Args:
        album_id: The album.
    """
    turn_down(get_store(), album_id)
    return redirect(url_for("albums.detail", album_id=album_id) + "#listen")


@blueprint.post("/<int:album_id>/place")
def place(album_id: int):
    """Stand an album that waits for a place at its suggested spot, or at one in another cluster.

    Args:
        album_id: The album.
    """
    store = get_store()
    if all(album.id != album_id for album in store.load(Album)):
        abort(404)
    constants = load_settings(store.data_dir).width_constants
    cluster_id = request.form.get("cluster", type=int)
    if cluster_id is None:
        spot = place_at_spot(store, album_id, constants)
    else:
        spot = place_in_cluster(store, album_id, cluster_id, constants, bool(request.form.get("confirm_cluster")))
    back = request.form.get("back")
    if back == "list":
        return redirect(url_for("browse.unplaced", placed=album_id if spot else None))
    if back == "dashboard":
        return redirect(url_for("dashboard.index", placed=album_id if spot else None))
    return redirect(url_for("albums.detail", album_id=album_id, placed=1 if spot else None))


@blueprint.get("/<int:album_id>/make-room")
def make_room(album_id: int):
    """What to pass on to the next shelves so that an album fits at its suggested spot.

    Args:
        album_id: The album.
    """
    store = get_store()
    settings = load_settings(store.data_dir)
    room = described_room(store, album_id, settings.width_constants, settings.table_records)
    if room is None:
        # It fits by now, stands somewhere, or has no spot: its own page says which.
        return redirect(url_for("albums.detail", album_id=album_id, tab="manage"))
    return render_template("albums/make_room.html", album_id=album_id, changed=request.args.get("changed"), **room)


@blueprint.post("/<int:album_id>/make-room")
def carry_out_making_room(album_id: int):
    """Pass the albums on as shown and stand the new one at its spot.

    Args:
        album_id: The album.
    """
    store = get_store()
    settings = load_settings(store.data_dir)
    try:
        carry_out_room(store, album_id, settings.width_constants, settings.table_records, request.form.get("shown", ""))
    except ShelvesChanged:
        return redirect(url_for("albums.make_room", album_id=album_id, changed=1))
    return redirect(url_for("albums.detail", album_id=album_id, placed=1))


@blueprint.get("/widths")
def widths():
    """The Album widths screen: what is to measure, and what was measured."""
    store = get_store()
    artists = {artist.id: artist.name for artist in store.load(Artist)}
    rows = sorted(
        (
            {"album": album, "artist": artists.get(album.artist_id, "")}
            for album in albums_taking_part(store)
            if not album.width_confirmed or album.manual_width_cm is not None
        ),
        key=lambda row: (row["artist"].casefold(), row["album"].title.casefold()),
    )
    return render_template(
        "albums/widths.html",
        to_measure=[row for row in rows if row["album"].manual_width_cm is None],
        measured=[row for row in rows if row["album"].manual_width_cm is not None],
        error=request.args.get("error"),
    )


@blueprint.get("/widths/full-shelves")
def full_shelves():
    """The album-width figures as the shelves said to be full lead to them, to look at first."""
    figures = described_figures(get_store(), request.args.getlist("shelf", type=int))
    return render_template(
        "albums/full_shelves.html",
        nothing_ticked=request.args.get("work") and not figures["chosen"],
        done=request.args.get("done"),
        changed=request.args.get("changed"),
        **figures,
    )


@blueprint.post("/widths/full-shelves")
def accept_full_shelves():
    """Use the figures as shown: they become the settings, and every album is estimated again."""
    shelf_ids = request.form.getlist("shelf", type=int)
    try:
        accept_figures(get_store(), shelf_ids, request.form.get("shown", ""))
    except FiguresChanged:
        return redirect(url_for("albums.full_shelves", shelf=shelf_ids, changed=1))
    return redirect(url_for("albums.full_shelves", done=1))


@blueprint.post("/<int:album_id>/width")
def set_width(album_id: int):
    """Set or clear an album's measured width.

    Args:
        album_id: The album.
    """
    store = get_store()
    text = request.form.get("width_cm", "").strip()
    width = parse_number(text) if text else None
    # The form on an album's own page sends the visitor back there.
    on_album = request.form.get("next") == "album"
    if text and (width is None or width <= 0):
        message = _("A width has to be a number of centimetres above zero.")
        if on_album:
            return redirect(url_for("albums.detail", album_id=album_id, tab="manage", error=message))
        return redirect(url_for("albums.widths", error=message) + f"#album-{album_id}")
    # An empty width goes back to the estimate.
    set_measured_width(store, album_id, width)
    if on_album:
        return redirect(url_for("albums.detail", album_id=album_id, tab="manage"))
    return redirect(url_for("albums.widths") + f"#album-{album_id}")
