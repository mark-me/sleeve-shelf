"""Making room on a full shelf: the fewest albums to pass on to the shelves next to it."""

from dataclasses import dataclass

from sleeve_shelf.sorting.placement import TOLERANCE_CM


@dataclass(frozen=True, slots=True)
class StandingShelf:
    """A shelf with what stands on it.

    Attributes:
        shelf_id: The shelf.
        cabinet_id: Its cabinet.
        width_cm: Its width.
        albums: What stands on it as (album, width), from left to right.
    """

    shelf_id: int
    cabinet_id: int
    width_cm: float
    albums: tuple[tuple[int, float], ...]

    @property
    def filled_cm(self) -> float:
        """The width its albums take."""
        return sum(width for _, width in self.albums)

    @property
    def limit_cm(self) -> float:
        """How full it may get: its width, or what it holds already when that is more."""
        return max(self.width_cm, self.filled_cm) + TOLERANCE_CM


@dataclass(frozen=True, slots=True)
class Push:
    """Albums passed on from one end of a shelf to the near end of the shelf next to it.

    Attributes:
        from_shelf_id: The shelf they leave.
        to_shelf_id: The shelf they go to.
        to_start: Whether they go to its start, coming from the shelf before it; else to its end.
        album_ids: The albums, from left to right.
    """

    from_shelf_id: int
    to_shelf_id: int
    to_start: bool
    album_ids: tuple[int, ...]


def make_room(
    shelves: list[StandingShelf], at: int, before: int, width_cm: float, bound: dict[int, int]
) -> list[Push] | None:
    """The fewest albums to pass on so that one more fits on a shelf, the order staying as it is.

    Albums leave the shelf at its start, for the end of the shelf before it, or at its end, for the
    start of the shelf after it, or both. A shelf without room for them passes albums on in the same
    way, at its other end. No shelf gets fuller than its width, or than it is now when that is more:
    a shelf that holds more than its width says is not emptied along the way.

    Args:
        shelves: The shelves in walking order.
        at: Which of them the new album goes on.
        before: How many albums there stand before its spot.
        width_cm: The width of the new album.
        bound: The cabinet a location rule binds an album to, by album; it does not leave it.

    Returns:
        What to pass on, in an order in which every shelf has room when its turn comes; none when the
        album fits as it is, or None when there is no way.
    """
    shelf = shelves[at]
    widths = [width for _, width in shelf.albums]
    after = len(widths) - before
    best: list[Push] | None = None
    for left in range(before + 1):
        over = shelf.filled_cm - sum(widths[:left]) + width_cm - shelf.limit_cm
        right = _how_many(widths[::-1][:after], over)
        if right is None:
            continue
        ways = (_pass_on(shelves, at, -1, left, bound), _pass_on(shelves, at, 1, right, bound))
        if None in ways:
            continue
        found = ways[0] + ways[1]
        if best is None or _cost(found) < _cost(best):
            best = found
    return best


def count_albums(pushes: list[Push]) -> int:
    """How many albums are passed on.

    Args:
        pushes: What is passed on.

    Returns:
        The number of albums.
    """
    return sum(len(push.album_ids) for push in pushes)


def _cost(pushes: list[Push]) -> tuple[int, int]:
    """Fewer albums go before fewer shelves."""
    return count_albums(pushes), len(pushes)


def _how_many(widths: list[float], over: float) -> int | None:
    """How many of these, from the first on, make up what is too much; None when all do not."""
    for count in range(len(widths) + 1):
        if sum(widths[:count]) >= over:
            return count
    return None


def _pass_on(
    shelves: list[StandingShelf], at: int, step: int, count: int, bound: dict[int, int]
) -> list[Push] | None:
    """Pass albums on in one direction until a shelf has room, the furthest shelf first."""
    pushes: list[Push] = []
    while count:
        source, at = shelves[at], at + step
        if not 0 <= at < len(shelves):
            return None
        target = shelves[at]
        leaving = source.albums[-count:] if step > 0 else source.albums[:count]
        if target.cabinet_id != source.cabinet_id and any(
            bound.get(album_id) == source.cabinet_id for album_id, _ in leaving
        ):
            return None
        pushes.insert(
            0, Push(source.shelf_id, target.shelf_id, step > 0, tuple(album_id for album_id, _ in leaving))
        )
        # The far end first: what came in stands at the near end.
        far_end = [width for _, width in (reversed(target.albums) if step > 0 else target.albums)]
        coming = sum(width for _, width in leaving)
        needed = _how_many(far_end, target.filled_cm + coming - target.limit_cm)
        if needed is None:
            return None
        count = needed
    return pushes
