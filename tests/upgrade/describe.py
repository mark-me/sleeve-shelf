"""What a data directory holds, in plain names and numbers: to compare a release's with this code's.

The release that made the data writes this down with its own code (make_data.py), and the upgrade
test works it out again with the code as it is now. When something it uses is renamed, change it here:
the expected.json of the releases stays as it is.
"""

import hashlib
from pathlib import Path

from sleeve_shelf.config import load_settings
from sleeve_shelf.domain import (
    Album,
    AliasGroup,
    Artist,
    ArtistClusterAssignment,
    Cabinet,
    Cluster,
    EraBand,
    FamilyDismissal,
    LocationRule,
    MatchProposal,
    Placement,
    ProposedPlacement,
    Reorganisation,
    Shelf,
    TargetPlacement,
    in_order,
)
from sleeve_shelf.library.versions import list_versions
from sleeve_shelf.persistence import JsonStore

SETTINGS = (
    "base_width_cm",
    "surcharge_180_gram_cm",
    "surcharge_gatefold_cm",
    "showcase_fill_percent",
    "shelf_room_percent",
    "table_records",
)


def describe(data_dir: Path) -> dict:
    """What the owner put in this data directory.

    Args:
        data_dir: The data directory.

    Returns:
        The collection, its layouts and the settings, made of what JSON can hold.
    """
    store = JsonStore(data_dir)
    artists = {artist.id: artist for artist in store.load(Artist)}
    clusters = {cluster.id: cluster.name for cluster in in_order(store.load(Cluster))}
    families = {group.id: group.label for group in store.load(AliasGroup)}
    cabinets = {cabinet.id: cabinet for cabinet in in_order(store.load(Cabinet))}
    shelves = {
        shelf.id: shelf
        for cabinet in cabinets.values()
        for shelf in in_order([s for s in store.load(Shelf) if s.cabinet_id == cabinet.id])
    }
    albums = {album.id: album for album in store.load(Album)}
    title = {a.id: f"{artists[a.artist_id].name} - {a.title}" for a in albums.values()}
    settings = load_settings(data_dir)

    def rows(placements: list) -> dict[str, list[str]]:
        standing: dict[str, list[str]] = {}
        for p in sorted(placements, key=lambda p: (list(shelves).index(p.shelf_id), p.position)):
            shelf = shelves[p.shelf_id]
            standing.setdefault(f"{cabinets[shelf.cabinet_id].name} > {shelf.name}", []).append(title[p.album_id])
        return standing

    named = {
        "artist": {i: artist.name for i, artist in artists.items()},
        "album": title,
        "alias_group": families,
        "cluster": clusters,
    }
    return {
        "albums": {
            title[a.id]: {
                "year": a.original_release_year,
                "width": a.width_cm,
                "measured": a.manual_width_cm,
                "release": a.release_id,
                "discs": a.format_tokens.disc_count if a.format_tokens else None,
                "new": a.new_purchase,
                "own_cover": _print_of(data_dir / "album_covers", a.own_cover_file),
            }
            for a in albums.values()
        },
        "artists": {
            artist.name: {
                "start_year": artist.start_year,
                "family": families.get(artist.alias_group_id),
                "own_picture": _print_of(data_dir / "artist_pictures", artist.picture_file),
            }
            for artist in artists.values()
        },
        "clusters": list(clusters.values()),
        "artist_clusters": {
            artists[a.artist_id].name: [clusters[a.cluster_id], a.confirmed] for a in store.load(ArtistClusterAssignment)
        },
        "era_bands": sorted([artists[b.artist_id].name, b.label] for b in store.load(EraBand)),
        "turned_down_families": sorted(artists[d.anchor_artist_id].name for d in store.load(FamilyDismissal)),
        "rules": [
            [r.target_type.value, named[r.target_type.value][r.target_id], cabinets[r.cabinet_id].name, r.note]
            for r in store.load(LocationRule)
        ],
        "cabinets": [[c.name, c.location, c.outside_sorting] for c in cabinets.values()],
        "shelves": [
            [cabinets[s.cabinet_id].name, s.name, s.width_cm, s.width_measured, s.type and s.type.value, s.is_showcase]
            for s in shelves.values()
        ],
        "layout": rows(store.load(Placement)),
        "proposal": rows(store.load(ProposedPlacement)),
        "versions": {version.name: rows(store.load_snapshot(version.name)) for version in list_versions(store)},
        "reorganisation": [
            {
                "table": r.table_records,
                "to_move": r.to_move,
                "moved": r.moved,
                "on_table": [title[i] for i in r.on_table],
                "target": rows(store.load(TargetPlacement)),
            }
            for r in store.load(Reorganisation)
        ],
        "matches_to_confirm": sorted([title[m.album_id], m.release_id] for m in store.load(MatchProposal)),
        "settings": {name: getattr(settings, name) for name in SETTINGS},
    }


def _print_of(folder: Path, name: str | None) -> str | None:
    """The fingerprint of a file of the owner's own, so that it is known to be the same file."""
    return hashlib.sha256((folder / name).read_bytes()).hexdigest() if name else None
