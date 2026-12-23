"""Application service for the album-width figures: worked out from measured shelves that are full."""

import math
from dataclasses import dataclass
from enum import StrEnum

from sleeve_shelf.config import load_settings, save_settings
from sleeve_shelf.domain import Album, Cabinet, Placement, Shelf, WidthConstants, in_order
from sleeve_shelf.library.widths import apply_width_constants
from sleeve_shelf.persistence import JsonStore


class Refusal(StrEnum):
    """Why nothing can be worked out from a shelf."""

    SHOWCASE = "showcase"
    UNMEASURED_BOX = "unmeasured_box"
    NOTHING_ESTIMATED = "nothing_estimated"
    MEASURED_ALBUMS_FILL_IT = "measured_albums_fill_it"


class FiguresChanged(ValueError):
    """The figures are no longer what was shown: nothing was changed."""


@dataclass(frozen=True, slots=True)
class MeasuredShelf:
    """A shelf with a measured width, and what the app has on it.

    Attributes:
        shelf_id: The shelf.
        cabinet: The name of its cabinet.
        name: Its name.
        width_cm: Its measured width.
        album_count: How many albums the app has on it.
        fixed_cm: The width of its albums that were measured.
        estimated_cm: The width of the others, as estimated now.
        refusal: Why nothing can be worked out from it, if so.
    """

    shelf_id: int
    cabinet: str
    name: str
    width_cm: float
    album_count: int
    fixed_cm: float
    estimated_cm: float
    refusal: Refusal | None

    @property
    def filled_cm(self) -> float:
        """The width all its albums take, as the app has it now."""
        return self.fixed_cm + self.estimated_cm


def measured_shelves(store: JsonStore) -> list[MeasuredShelf]:
    """The shelves with a measured width, in walking order.

    Args:
        store: The store of the collection.

    Returns:
        The shelves, those nothing can be worked out from included, with the reason.
    """
    constants = load_settings(store.data_dir).width_constants
    albums = {album.id: album for album in store.load(Album)}
    on_shelf: dict[int, list[Album]] = {}
    for p in store.load(Placement):
        if p.album_id in albums:
            on_shelf.setdefault(p.shelf_id, []).append(albums[p.album_id])
    shelves = [shelf for shelf in store.load(Shelf) if shelf.width_measured and shelf.width_cm]
    return [
        _measured_shelf(shelf, cabinet.name, on_shelf.get(shelf.id, []), constants)
        for cabinet in in_order(store.load(Cabinet))
        for shelf in in_order([s for s in shelves if s.cabinet_id == cabinet.id])
    ]


def _measured_shelf(shelf: Shelf, cabinet: str, albums: list[Album], constants: WidthConstants) -> MeasuredShelf:
    estimated = [album for album in albums if album.manual_width_cm is None]
    fixed_cm = sum(album.manual_width_cm for album in albums if album.manual_width_cm is not None)
    # Not the rounded width kept with the album: the figures are to follow from it exactly.
    estimated_cm = sum(
        album.format_tokens.estimated_width_cm(constants) if album.format_tokens else constants.base_per_disc
        for album in estimated
    )
    refusal = None
    if shelf.is_showcase:
        refusal = Refusal.SHOWCASE
    elif any(album.format_tokens and album.format_tokens.is_compound for album in estimated):
        refusal = Refusal.UNMEASURED_BOX
    elif not estimated:
        refusal = Refusal.NOTHING_ESTIMATED
    elif fixed_cm >= shelf.width_cm:
        refusal = Refusal.MEASURED_ALBUMS_FILL_IT
    return MeasuredShelf(
        shelf.id, cabinet, shelf.name, shelf.width_cm, len(albums), fixed_cm, estimated_cm, refusal
    )


def scaled(constants: WidthConstants, shelves: list[MeasuredShelf]) -> WidthConstants | None:
    """The figures with which the albums on these full shelves take the width the shelves have.

    One factor for all three: what is left of the shelves beside the measured albums, divided by the
    estimates of the others. A full shelf is one measurement, which cannot tell the figures apart.

    Args:
        constants: The figures the shelves were estimated with.
        shelves: The shelves that are full.

    Returns:
        The new figures, or None when nothing can be worked out from the shelves.
    """
    estimated = sum(shelf.estimated_cm for shelf in shelves)
    if estimated <= 0 or any(shelf.refusal for shelf in shelves):
        return None
    factor = sum(shelf.width_cm - shelf.fixed_cm for shelf in shelves) / estimated
    figures = [
        _rounded_down(figure * factor)
        for figure in (constants.base_per_disc, constants.surcharge_180_gram_per_disc, constants.surcharge_gatefold)
    ]
    return WidthConstants(*figures) if figures[0] > 0 else None


def _rounded_down(figure: float) -> float:
    """To thousandths, and never up: a shelf that is just full would else come out too full."""
    return math.floor(figure * 1000 + 1e-6) / 1000


def _key(figures: WidthConstants) -> str:
    """The figures in short: to tell whether they are still the ones that were shown."""
    return f"{figures.base_per_disc}/{figures.surcharge_180_gram_per_disc}/{figures.surcharge_gatefold}"


def described_figures(store: JsonStore, shelf_ids: list[int]) -> dict:
    """What the screen shows: the measured shelves, and the figures the chosen ones lead to.

    Args:
        store: The store of the collection.
        shelf_ids: The shelves said to be full; those nothing can be worked out from do not count.

    Returns:
        What the screen's template uses, by name.
    """
    shelves = measured_shelves(store)
    full = [shelf for shelf in shelves if shelf.shelf_id in shelf_ids and shelf.refusal is None]
    now = load_settings(store.data_dir).width_constants
    new = scaled(now, full) if full else None
    return {
        "shelves": shelves,
        "chosen": [shelf.shelf_id for shelf in full],
        "now": now,
        "new": new,
        "key": _key(new) if new else None,
    }


def accept_figures(store: JsonStore, shelf_ids: list[int], shown: str) -> None:
    """Make the figures these full shelves lead to the settings, and estimate every album again.

    Args:
        store: The store of the collection.
        shelf_ids: The shelves said to be full.
        shown: The key of the figures the owner looked at.

    Raises:
        FiguresChanged: The shelves lead to other figures by now; nothing was changed.
    """
    figures = described_figures(store, shelf_ids)
    if figures["new"] is None or figures["key"] != shown:
        raise FiguresChanged
    new = figures["new"]
    settings = load_settings(store.data_dir)
    settings.base_width_cm = new.base_per_disc
    settings.surcharge_180_gram_cm = new.surcharge_180_gram_per_disc
    settings.surcharge_gatefold_cm = new.surcharge_gatefold
    save_settings(store.data_dir, settings)
    apply_width_constants(store, new)
