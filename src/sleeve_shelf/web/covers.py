"""Covers: the album covers and artist pictures kept in the data directory."""

from flask import Blueprint, abort, current_app, g, send_from_directory, url_for

from sleeve_shelf.domain import OWN_COVER
from sleeve_shelf.fetching.covers import (
    ALBUM_DIR,
    ARTIST_DIR,
    COVER_DIR,
    cover_name,
    stored_names,
)
from sleeve_shelf.web.login import is_owner

blueprint = Blueprint("covers", __name__, url_prefix="/covers")

# A file is named after the address of its image, so it never changes.
CACHE_SECONDS = 365 * 24 * 60 * 60


@blueprint.get("/<folder>/<name>")
def file(folder: str, name: str):
    """A stored cover or picture, for the owner only: Discogs licenses its images for personal use.

    Args:
        folder: The folder of covers or of pictures.
        name: The file.
    """
    if folder not in (ALBUM_DIR, ARTIST_DIR) or not name.endswith(".jpg"):
        abort(404)
    response = send_from_directory(
        current_app.config["DATA_DIR"] / COVER_DIR / folder, name, max_age=CACHE_SECONDS
    )
    # A proxy in between must not keep the owner's copy and hand it to a visitor.
    response.cache_control.public = None
    response.cache_control.private = True
    return response


def local_cover(url: str | None) -> str | None:
    """The address a page shows an image from: the stored copy when there is one, else Discogs.

    A visitor gets every image straight from Discogs, but for the ones the owner added.

    Args:
        url: The address at Discogs.

    Returns:
        The address to show it from.
    """
    if not url:
        return url
    if url.startswith(OWN_COVER):
        return url_for("albums.own_cover", name=url.removeprefix(OWN_COVER))
    if not is_owner():
        return url
    if "cover_names" not in g:
        g.cover_names = stored_names(current_app.config["DATA_DIR"])
    name = cover_name(url)
    for folder in (ALBUM_DIR, ARTIST_DIR):
        if f"{folder}/{name}" in g.cover_names:
            return url_for("covers.file", folder=folder, name=name)
    return url
