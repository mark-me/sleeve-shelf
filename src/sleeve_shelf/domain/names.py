"""Names as they are compared and shown: Discogs tells apart people of one name with a "(2)"."""

import re
from collections import Counter
from collections.abc import Iterable

from sleeve_shelf.domain.catalog import Artist


def sort_name(name: str) -> str:
    """A name as it is compared and sorted.

    Without Discogs' "(2)" suffix, case-insensitive, and with any run of spaces as one. The suffix
    goes first and the spaces after, rather than in one pattern with a leading whitespace match,
    which takes quadratic time on a long run of spaces — and a search text typed by a user passes
    through here.

    Args:
        name: The name.

    Returns:
        The name as compared.
    """
    return " ".join(re.sub(r"\(\d+\)", "", name).casefold().split())


def plain_name(name: str) -> str:
    """A name without Discogs' "(3)", which tells apart people of one name on Discogs only.

    Args:
        name: The name as Discogs gives it.

    Returns:
        The name as shown.
    """
    # Within a joint billing too: "Them (3) Featuring: Van Morrison".
    return re.sub(r" ?\(\d+\)(?=[\s,]|$)", "", name).strip() or name


def find_by_name(artists: Iterable[Artist], name: str) -> Artist | None:
    """The artist of a name as the app shows it, or as Discogs has it.

    Args:
        artists: All artists of the collection.
        name: What was typed or chosen, in any case.

    Returns:
        The artist, or None when none is called that.
    """
    artists = list(artists)
    shown = shown_names(artists)
    wanted = name.casefold()
    return next((a for a in artists if wanted in (a.name.casefold(), shown[a.id].casefold())), None)


def shown_names(artists: Iterable[Artist]) -> dict[int, str]:
    """The names the app shows: without Discogs' number, unless two artists would then be called the same.

    Args:
        artists: All artists of the collection.

    Returns:
        The names by artist id; those that differ only by the number keep it.
    """
    artists = list(artists)
    called = Counter(sort_name(artist.name) for artist in artists)
    return {
        artist.id: plain_name(artist.name) if called[sort_name(artist.name)] == 1 else artist.name for artist in artists
    }
