"""The colour of each cluster, the same on every screen.

Clusters next to each other on the shelves are mostly in view together, so colours next to each
other must not look alike: each next cluster turns the hue by the golden angle, and lightness goes
round in three steps. With tens of clusters some still come close; the name beside the colour tells
them apart.
"""

import colorsys
from typing import NamedTuple

from flask import g

from sleeve_shelf.domain import Cluster, in_order
from sleeve_shelf.web.context import get_store

_GOLDEN_ANGLE = 137.508
_SATURATION = 62
_LIGHTNESS = (38, 52, 66)


class ClusterColour(NamedTuple):
    """A cluster's colour, with the colour of text that can be read on it.

    Attributes:
        colour: The colour, as CSS and Cytoscape write it.
        text: Black or white, whichever stands out more.
    """

    colour: str
    text: str


def colour_at(index: int) -> ClusterColour:
    """The colour of the cluster at this place in the order of the clusters.

    Args:
        index: The place, from 0.

    Returns:
        The colour.
    """
    hue = round(index * _GOLDEN_ANGLE % 360) % 360
    lightness = _LIGHTNESS[index % len(_LIGHTNESS)]
    rgb = colorsys.hls_to_rgb(hue / 360, lightness / 100, _SATURATION / 100)
    linear = [part / 12.92 if part <= 0.04045 else ((part + 0.055) / 1.055) ** 2.4 for part in rgb]
    luminance = 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]
    # Where black and white stand out equally (WCAG's contrast): sqrt(1.05 * 0.05) - 0.05.
    return ClusterColour(f"hsl({hue}, {_SATURATION}%, {lightness}%)", "#000" if luminance > 0.179 else "#fff")


def cluster_colours() -> dict[int, ClusterColour]:
    """The colour of every cluster, worked out once per request.

    Returns:
        The colours by cluster id.
    """
    if "cluster_colours" not in g:
        clusters = in_order(get_store().load(Cluster))
        g.cluster_colours = {cluster.id: colour_at(index) for index, cluster in enumerate(clusters)}
    return g.cluster_colours


def cluster_style(cluster_id: int | None) -> str:
    """The colour of a cluster for a style attribute; the stylesheet decides what is done with it.

    Args:
        cluster_id: The cluster, if any.

    Returns:
        The custom properties, or nothing without a cluster.
    """
    found = cluster_colours().get(cluster_id)
    return f"--cluster: {found.colour}; --on-cluster: {found.text};" if found else ""
