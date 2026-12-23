"""Physical placement: filling the shelves with the albums in shelf order."""

from collections import Counter
from dataclasses import dataclass

from sleeve_shelf.sorting.order import OrderedAlbum

# Widths are estimates in tenths of a millimetre at best; don't let rounding refuse an album.
TOLERANCE_CM = 0.001


@dataclass(frozen=True, slots=True)
class Spot:
    """Where an album stands in a filled layout.

    Attributes:
        album_id: The album.
        shelf_id: The shelf.
        position: Its place on the shelf.
    """

    album_id: int
    shelf_id: int
    position: int


def place(
    albums: list[tuple[int, float, int | None]],
    shelves: list[tuple[int, int, float]],
    standing: dict[int, int] | None = None,
) -> tuple[list[Spot], list[int]]:
    """Fill the shelves, honouring the cabinet some albums are bound to by a location rule.

    A rule binds albums to a cabinet without reserving it: the albums without a rule run on over
    every cabinet in turn, and a cabinet with bound albums takes as many of them as still fit next
    to what is bound to it. Within a cabinet the albums keep the order they are given in. Bound
    albums that don't fit in their cabinet are left out, not put elsewhere.

    Args:
        albums: As (id, width, mandatory cabinet or None) in shelf order.
        shelves: As (id, cabinet, width) in walking order.
        standing: The shelf each album stands on now: the boundaries between the shelves are then
            chosen so as many albums as possible stay where they are (see fill_shelves_keeping);
            without, each shelf is filled to the brim.

    Returns:
        The spots, and the ids of the albums left out.
    """
    if all(cabinet_id is None for _, _, cabinet_id in albums):
        # Without rules the row runs over all shelves at once, the boundaries free to fall anywhere.
        widths = [(album_id, width) for album_id, width, _ in albums]
        shelf_widths = [(shelf_id, width) for shelf_id, _, width in shelves]
        if standing is None:
            return fill_shelves(widths, shelf_widths)
        return fill_shelves_keeping(widths, shelf_widths, standing)
    rank = {album_id: index for index, (album_id, _, _) in enumerate(albums)}
    width_of = {album_id: width for album_id, width, _ in albums}
    free = [album_id for album_id, _, cabinet_id in albums if cabinet_id is None]
    spots: list[Spot] = []
    left_out: list[int] = []
    for cabinet, shelf_widths in _cabinets(shelves):
        bound = [album_id for album_id, _, cabinet_id in albums if cabinet_id == cabinet]
        bound_spots, bound_left = fill_shelves([(a, width_of[a]) for a in bound], shelf_widths)
        left_out += bound_left
        bound = [spot.album_id for spot in bound_spots]
        # An album wider than every shelf here waits for a cabinet with a wider shelf.
        widest = max(width for _, width in shelf_widths)
        fitting = [album_id for album_id in free if width_of[album_id] <= widest + TOLERANCE_CM]
        taken = fitting[: _most_that_fit(bound, fitting, width_of, rank, shelf_widths)]
        row = sorted(bound + taken, key=rank.__getitem__)
        chosen = set(taken)
        free = [album_id for album_id in free if album_id not in chosen]
        widths = [(album_id, width_of[album_id]) for album_id in row]
        cabinet_spots, _none = (
            fill_shelves(widths, shelf_widths)
            if standing is None
            else fill_shelves_keeping(widths, shelf_widths, standing)
        )
        spots += cabinet_spots
    # Bound to a cabinet without a shelf to fill, or runs off the last shelf.
    placed = {spot.album_id for spot in spots} | set(left_out)
    left_out += [album_id for album_id, _, _ in albums if album_id not in placed]
    return spots, left_out


def place_in_own_cabinet(
    albums: list[tuple[int, float, int | None]],
    shelves: list[tuple[int, int, float]],
    homes: dict[int, int],
    standing: dict[int, int],
) -> tuple[list[Spot], list[int]]:
    """Fill the shelves with each album in its own cabinet, sorted within it: a calm proposal.

    What a location rule binds to a cabinet goes first, and nowhere else. Then each album goes in
    its own cabinet, in the order given, while there is room: first those that stand on a shelf, so a
    new purchase pushes none of them out. One that does not fit there, or has no cabinet of its own,
    goes to the first cabinet that has room for it.

    Args:
        albums: As (id, width, mandatory cabinet or None) in shelf order.
        shelves: As (id, cabinet, width) in walking order.
        homes: Each album's own cabinet.
        standing: The shelf each album stands on now, to keep as many as possible on it.

    Returns:
        The spots, and the ids of the albums left out.
    """
    rank = {album_id: index for index, (album_id, _, _) in enumerate(albums)}
    width_of = {album_id: width for album_id, width, _ in albums}
    cabinets = dict(_cabinets(shelves))
    rows: dict[int, list[int]] = {cabinet: [] for cabinet in cabinets}

    def takes(cabinet: int | None, album_id: int) -> bool:
        if cabinet not in cabinets:
            return False
        row = sorted([*rows[cabinet], album_id], key=rank.__getitem__)
        if fill_shelves([(a, width_of[a]) for a in row], cabinets[cabinet])[1]:
            return False
        rows[cabinet] = row
        return True

    left_out = [a for a, _, bound in albums if bound is not None and not takes(bound, a)]
    # What stands on a shelf goes before what stands nowhere yet, which takes the room left.
    free = sorted((a for a, _, bound in albums if bound is None), key=lambda a: a not in standing)
    loose = [a for a in free if not takes(homes.get(a), a)]
    left_out += [a for a in loose if not any(takes(cabinet, a) for cabinet in cabinets)]
    spots: list[Spot] = []
    for cabinet, shelf_widths in cabinets.items():
        spots += fill_shelves_keeping([(a, width_of[a]) for a in rows[cabinet]], shelf_widths, standing)[0]
    return spots, left_out


def own_cabinets(ordered: list[OrderedAlbum], cabinet_of: dict[int, int]) -> dict[int, int]:
    """The cabinet each album belongs in when every album stays where it is.

    One that stands is at home where it stands. One that stands nowhere goes where most albums of
    its artist or family stand, else most of its era in its cluster, else most of its cluster.

    Args:
        ordered: The albums in shelf order.
        cabinet_of: The cabinet of the albums that stand on a shelf to be filled.

    Returns:
        The cabinet by album id, without the albums nothing points to a cabinet for.
    """

    def groups(o: OrderedAlbum) -> list[tuple]:
        unit = ("unit", o.cluster_id, o.unit_name)
        return [unit] if o.cluster_id is None else [unit, ("era", o.cluster_id, o.band), ("cluster", o.cluster_id)]

    standing: dict[tuple, Counter[int]] = {}
    for o in ordered:
        if o.album_id in cabinet_of:
            for group in groups(o):
                standing.setdefault(group, Counter())[cabinet_of[o.album_id]] += 1
    homes = dict(cabinet_of)
    for o in ordered:
        found = next((standing[group] for group in groups(o) if group in standing), None)
        if o.album_id not in homes and found:
            homes[o.album_id] = found.most_common(1)[0][0]
    return homes


def _cabinets(shelves: list[tuple[int, int, float]]) -> list[tuple[int, list[tuple[int, float]]]]:
    """The shelves per cabinet, the cabinets in the order they are first walked to."""
    grouped: dict[int, list[tuple[int, float]]] = {}
    for shelf_id, cabinet_id, width in shelves:
        grouped.setdefault(cabinet_id, []).append((shelf_id, width))
    return list(grouped.items())


def _most_that_fit(
    bound: list[int],
    free: list[int],
    width_of: dict[int, float],
    rank: dict[int, int],
    shelf_widths: list[tuple[int, float]],
) -> int:
    """How many of the free albums, from the front, a cabinet takes next to its bound albums."""

    def fits(count: int) -> bool:
        row = sorted(bound + free[:count], key=rank.__getitem__)
        return not fill_shelves([(a, width_of[a]) for a in row], shelf_widths)[1]

    room = sum(width for _, width in shelf_widths) - sum(width_of[a] for a in bound)
    # Never more than the width allows; then fewer until they fit on the shelves one by one.
    count, used = 0, 0.0
    while count < len(free) and used + width_of[free[count]] <= room + TOLERANCE_CM:
        used += width_of[free[count]]
        count += 1
    while count > 0 and not fits(count):
        count -= 1
    return count


def fill_shelves(
    album_widths: list[tuple[int, float]], shelf_widths: list[tuple[int, float]]
) -> tuple[list[Spot], list[int]]:
    """Stand the albums on the shelves, both given in the order they are walked.

    Each shelf is filled until the next album no longer fits; the row then continues on the next
    shelf that has room for it, so an artist can run on across shelves. An album no remaining shelf
    has room for is left out — never squeezed in, and never put back on a shelf already passed.

    Args:
        album_widths: The albums as (id, width).
        shelf_widths: The shelves as (id, width).

    Returns:
        The spots, and the ids of the albums that did not fit.
    """
    remaining = [width for _, width in shelf_widths]
    filled = [0] * len(shelf_widths)
    spots: list[Spot] = []
    left_out: list[int] = []
    current = 0
    for album_id, width in album_widths:
        target = next(
            (
                index
                for index in range(current, len(shelf_widths))
                if remaining[index] + TOLERANCE_CM >= width
            ),
            None,
        )
        if target is None:
            left_out.append(album_id)
            continue
        current = target
        spots.append(Spot(album_id, shelf_widths[current][0], filled[current]))
        remaining[current] -= width
        filled[current] += 1
    return spots, left_out


_IMPOSSIBLE = -1


def _most_kept(
    row: list[tuple[int, float]], shelf_widths: list[tuple[int, float]], standing: dict[int, int]
) -> tuple[list[list[int]], list[list[int]]]:
    """best[j][i]: the most albums kept in place with the first i albums on the first j shelves.

    cut[j][i] says where shelf j starts for that.
    """
    n, m = len(row), len(shelf_widths)
    prefix = [0.0]
    for _, width in row:
        prefix.append(prefix[-1] + width)
    # stays[j][i]: how many of the first i albums stand on shelf j now.
    stays = []
    for shelf_id, _ in shelf_widths:
        counts = [0]
        for album_id, _ in row:
            counts.append(counts[-1] + (standing.get(album_id) == shelf_id))
        stays.append(counts)

    best = [[_IMPOSSIBLE] * (n + 1) for _ in range(m + 1)]
    cut = [[0] * (n + 1) for _ in range(m + 1)]
    best[0][0] = 0
    for j in range(1, m + 1):
        room = shelf_widths[j - 1][1] + TOLERANCE_CM
        kept = stays[j - 1]
        for i in range(n + 1):
            # The shelf takes albums k+1..i; walk k down while they fit.
            k = i
            while k >= 0 and prefix[i] - prefix[k] <= room:
                if best[j - 1][k] != _IMPOSSIBLE:
                    value = best[j - 1][k] + kept[i] - kept[k]
                    if value > best[j][i]:
                        best[j][i], cut[j][i] = value, k
                k -= 1
    return best, cut


def fill_shelves_keeping(
    album_widths: list[tuple[int, float]],
    shelf_widths: list[tuple[int, float]],
    standing: dict[int, int],
) -> tuple[list[Spot], list[int]]:
    """Stand the albums as fill_shelves does, keeping as many as possible on their shelf.

    The order along the shelves is the same, and the same albums are left out; only how far each
    shelf is filled differs. Each shelf takes a run of the albums that follow on from the previous
    one, possibly none, within its width. Among all ways to cut the row like that, the one that
    keeps the most albums on their shelf is chosen; on a tie, the earlier shelves fuller.

    Args:
        album_widths: The albums as (id, width).
        shelf_widths: The shelves as (id, width).
        standing: The shelf each album stands on now.

    Returns:
        The spots, and the ids of the albums that did not fit.
    """
    greedy, left_out = fill_shelves(album_widths, shelf_widths)
    leaving = set(left_out)
    row = [(album_id, width) for album_id, width in album_widths if album_id not in leaving]
    best, cut = _most_kept(row, shelf_widths, standing)
    if best[len(shelf_widths)][len(row)] == _IMPOSSIBLE:
        # Cannot happen when fill_shelves placed them all; keep its answer to be safe.
        return greedy, left_out
    spots: list[Spot] = []
    i = len(row)
    for j in range(len(shelf_widths), 0, -1):
        k = cut[j][i]
        shelf_id = shelf_widths[j - 1][0]
        spots[:0] = [Spot(row[index][0], shelf_id, index - k) for index in range(k, i)]
        i = k
    return spots, left_out
