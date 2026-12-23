"""Per-request access to the store, and what the screens show of it alike."""

from flask import current_app, g

from sleeve_shelf.domain import Album, Artist, plain_name, shown_names, sort_name
from sleeve_shelf.persistence import JsonStore


def get_store() -> JsonStore:
    """The store for the configured data directory, created once per request.

    Returns:
        The store.
    """
    if "store" not in g:
        g.store = JsonStore(current_app.config["DATA_DIR"])
    return g.store


def artist_name(name: str) -> str:
    """The name of an artist as shown, for the templates: Discogs' number left out where it can be.

    Args:
        name: The name as Discogs has it, of an artist in the collection or of one it proposes.

    Returns:
        The name without the number, unless another artist of the collection is called that.
    """
    if "artist_names" not in g:
        artists = get_store().load(Artist)
        shown = shown_names(artists)
        g.artist_names = {artist.name: shown[artist.id] for artist in artists}
        g.artist_names_taken = {sort_name(artist.name) for artist in artists}
    if name in g.artist_names:
        return g.artist_names[name]
    return name if sort_name(name) in g.artist_names_taken else plain_name(name)


def has_collection() -> bool:
    """Whether a collection has been loaded yet.

    Returns:
        True when there is one.
    """
    return get_store().exists(Album)


def shelf_fill(fill: dict[int, tuple[int, float]], shelf_id: int, digits: int | None = None) -> dict:
    """How full a shelf is, as the pages and the Layout's answers give it: albums and cm.

    Args:
        fill: The fill of all shelves, as BrowseQueries.shelf_fill gives it.
        shelf_id: The shelf.
        digits: Rounds the width to this many decimals.

    Returns:
        The albums and the width by name.
    """
    albums, filled_cm = fill.get(shelf_id, (0, 0.0))
    return {"albums": albums, "filled_cm": filled_cm if digits is None else round(filled_cm, digits)}


def parse_year(text: str) -> int | None:
    """A year as typed in a form.

    Args:
        text: What was typed.

    Returns:
        The year, or None when it isn't one between 1000 and 2100.
    """
    text = text.strip()
    year = int(text) if text.isdecimal() else 0
    return year if 1000 <= year <= 2100 else None


def parse_number(text: str) -> float | None:
    """A number as typed in a form, a decimal comma accepted.

    Args:
        text: What was typed.

    Returns:
        The number, or None when it isn't one.
    """
    try:
        return float(text.strip().replace(",", "."))
    except ValueError:
        return None
