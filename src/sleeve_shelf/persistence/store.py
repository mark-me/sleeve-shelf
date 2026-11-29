"""JSON file store: one file per entity, read and written through DuckDB."""

import json
import os
import re
import shutil
import threading
import time
from collections.abc import Callable, Iterable, Iterator
from contextlib import contextmanager
from dataclasses import asdict, dataclass, field, is_dataclass
from datetime import date, datetime
from enum import Enum
from pathlib import Path
from typing import Any

import duckdb

from sleeve_shelf.domain import (
    Album,
    AlbumListening,
    AliasGroup,
    Artist,
    ArtistClusterAssignment,
    ArtistEnrichment,
    Cabinet,
    Cluster,
    EraBand,
    EraBandSource,
    FamilyDismissal,
    UnrelatedArtists,
    FormatTokens,
    LocationRule,
    LocationRuleTarget,
    MasterEnrichment,
    MatchProposal,
    MusicianEnrichment,
    Placement,
    PlacementSource,
    ProposedPlacement,
    Reorganisation,
    ReleaseEnrichment,
    RuleSuggestionDismissal,
    Shelf,
    ShelfLayer,
    ShelfType,
    Style,
    Credit,
    ReleaseLabel,
    TargetPlacement,
    Track,
)

SNAPSHOT_DIR = "placements"
# What the name of a saved version is made of (see versions.save_version).
_SNAPSHOT_NAME = re.compile(r"[A-Za-z0-9_-]+")
SWAP_ATTEMPTS = 6


@dataclass(frozen=True, slots=True)
class _Table:
    """How one entity maps to its JSON file: columns with their DuckDB types."""

    filename: str
    columns: dict[str, str]
    decoders: dict[str, Callable[[Any], Any]] = field(default_factory=dict)
    # Columns that had another name in files written earlier: new name -> old name.
    # Such a file is still read; it gets the new names when it is next saved.
    renamed: dict[str, str] = field(default_factory=dict)


def _format_tokens(value: dict) -> FormatTokens:
    return FormatTokens(**{**value, "qualifiers": tuple(value["qualifiers"])})


_FORMAT_TOKENS_TYPE = (
    "STRUCT(disc_count INTEGER, is_180_gram BOOLEAN, is_gatefold BOOLEAN,"
    " is_compound BOOLEAN, qualifiers VARCHAR[])"
)

def _tracklist(value: list) -> tuple[Track, ...]:
    return tuple(
        Track(**{**track, "writers": None if track.get("writers") is None else tuple(track["writers"])})
        for track in value
    )


def _credits(value: list) -> tuple[Credit, ...]:
    return tuple(Credit(**credit) for credit in value)


def _labels(value: list) -> tuple[ReleaseLabel, ...]:
    return tuple(ReleaseLabel(**label) for label in value)


_PLACEMENT_COLUMNS = {
    "album_id": "INTEGER",
    "shelf_id": "INTEGER",
    "position": "INTEGER",
    "source": "VARCHAR",
}
# Until placements were per album only, the album was named by a unit id.
_PLACEMENT_RENAMED = {"album_id": "unit_id"}

@dataclass(slots=True)
class _IdMark:
    """The highest id ever handed out for one kind of entity, so that none is used twice."""

    name: str
    last_id: int


_TABLES: dict[type, _Table] = {
    _IdMark: _Table("id_marks.json", {"name": "VARCHAR", "last_id": "INTEGER"}),
    Cabinet: _Table(
        "cabinets.json",
        {
            "id": "INTEGER",
            "name": "VARCHAR",
            "location": "VARCHAR",
            "position": "INTEGER",
            "outside_sorting": "BOOLEAN",
        },
    ),
    Shelf: _Table(
        "shelves.json",
        {
            "id": "INTEGER",
            "cabinet_id": "INTEGER",
            "name": "VARCHAR",
            "width_cm": "DOUBLE",
            "type": "VARCHAR",
            "layer": "VARCHAR",
            "reachability_score": "INTEGER",
            "is_showcase": "BOOLEAN",
            "position": "INTEGER",
            "width_measured": "BOOLEAN",
        },
        {"type": ShelfType, "layer": ShelfLayer},
    ),
    Cluster: _Table(
        "clusters.json", {"id": "INTEGER", "name": "VARCHAR", "position": "INTEGER"}
    ),
    AliasGroup: _Table("alias_groups.json", {"id": "INTEGER", "label": "VARCHAR"}),
    LocationRule: _Table(
        "location_rules.json",
        {
            "id": "INTEGER",
            "target_type": "VARCHAR",
            "target_id": "INTEGER",
            "cabinet_id": "INTEGER",
            "note": "VARCHAR",
        },
        {"target_type": LocationRuleTarget},
    ),
    FamilyDismissal: _Table("family_dismissals.json", {"anchor_artist_id": "INTEGER"}),
    UnrelatedArtists: _Table("unrelated_artists.json", {"one": "INTEGER", "other": "INTEGER"}),
    RuleSuggestionDismissal: _Table(
        "rule_suggestion_dismissals.json",
        {"target_type": "VARCHAR", "target_id": "INTEGER", "cabinet_id": "INTEGER"},
        {"target_type": LocationRuleTarget},
    ),
    Artist: _Table(
        "artists.json",
        {
            "id": "INTEGER",
            "name": "VARCHAR",
            "alias_group_id": "INTEGER",
            "start_year": "INTEGER",
            "discogs_artist_id": "INTEGER",
            "picture_file": "VARCHAR",
        },
    ),
    ArtistClusterAssignment: _Table(
        "cluster_assignments.json",
        {"artist_id": "INTEGER", "cluster_id": "INTEGER", "confirmed": "BOOLEAN"},
    ),
    EraBand: _Table(
        "era_bands.json",
        {
            "id": "INTEGER",
            "artist_id": "INTEGER",
            "label": "VARCHAR",
            "position": "INTEGER",
            "source": "VARCHAR",
        },
        {"source": EraBandSource},
    ),
    Album: _Table(
        "albums.json",
        {
            "id": "INTEGER",
            "artist_id": "INTEGER",
            "title": "VARCHAR",
            "release_id": "INTEGER",
            "format_tokens": _FORMAT_TOKENS_TYPE,
            "computed_width_cm": "DOUBLE",
            "master_id": "INTEGER",
            "original_release_year": "INTEGER",
            "manual_width_cm": "DOUBLE",
            "width_confirmed": "BOOLEAN",
            "style_ids": "INTEGER[]",
            "era_band_id": "INTEGER",
            "cover_url": "VARCHAR",
            "cover_image_url": "VARCHAR",
            "original_year_confirmed": "BOOLEAN",
            "left_discogs": "BOOLEAN",
            "kept_after_discogs": "BOOLEAN",
            "new_purchase": "BOOLEAN",
            "added_on": "DATE",
            "own_cover_file": "VARCHAR",
        },
        {"format_tokens": _format_tokens},
    ),
    Style: _Table(
        "styles.json", {"id": "INTEGER", "name": "VARCHAR", "cluster_id": "INTEGER"}
    ),
    ReleaseEnrichment: _Table(
        "discogs_releases.json",
        {
            "release_id": "INTEGER",
            "styles": "VARCHAR[]",
            "master_id": "INTEGER",
            "fetched_at": "TIMESTAMP",
            "year": "INTEGER",
            "tracklist": "STRUCT(position VARCHAR, title VARCHAR, duration VARCHAR, writers BIGINT[])[]",
            "credits": "STRUCT(discogs_artist_id BIGINT, name VARCHAR, role VARCHAR, tracks VARCHAR)[]",
            "labels": "STRUCT(discogs_label_id BIGINT, name VARCHAR, catalogue_number VARCHAR)[]",
        },
        {"styles": tuple, "tracklist": _tracklist, "credits": _credits, "labels": _labels},
    ),
    MasterEnrichment: _Table(
        "discogs_masters.json",
        {"master_id": "INTEGER", "original_release_year": "INTEGER", "fetched_at": "TIMESTAMP"},
    ),
    AlbumListening: _Table(
        "listening.json",
        {
            "album_id": "INTEGER",
            "checked_at": "TIMESTAMP",
            "deezer_album_id": "BIGINT",
            "deezer_title": "VARCHAR",
            "deezer_artist": "VARCHAR",
            "deezer_cover": "VARCHAR",
            "turned_down": "BOOLEAN",
            "video_titles": "VARCHAR[]",
            "video_urls": "VARCHAR[]",
        },
        {"video_titles": tuple, "video_urls": tuple},
    ),
    ArtistEnrichment: _Table(
        "discogs_artists.json",
        {
            "discogs_artist_id": "INTEGER",
            "image_url": "VARCHAR",
            "thumb_url": "VARCHAR",
            "fetched_at": "TIMESTAMP",
            "member_ids": "INTEGER[]",
            "group_ids": "INTEGER[]",
            "alias_ids": "INTEGER[]",
        },
        {"member_ids": tuple, "group_ids": tuple, "alias_ids": tuple},
    ),
    MusicianEnrichment: _Table(
        "discogs_musicians.json",
        {
            "discogs_artist_id": "INTEGER",
            "image_url": "VARCHAR",
            "thumb_url": "VARCHAR",
            "fetched_at": "TIMESTAMP",
            "member_ids": "INTEGER[]",
            "group_ids": "INTEGER[]",
            "alias_ids": "INTEGER[]",
        },
        {"member_ids": tuple, "group_ids": tuple, "alias_ids": tuple},
    ),
    MatchProposal: _Table(
        "match_proposals.json",
        {
            "album_id": "INTEGER",
            "release_id": "INTEGER",
            "artist": "VARCHAR",
            "title": "VARCHAR",
            "score": "DOUBLE",
            "format_tokens": _FORMAT_TOKENS_TYPE,
            "cover_url": "VARCHAR",
            "cover_image_url": "VARCHAR",
        },
        {"format_tokens": _format_tokens},
    ),
    Placement: _Table(
        "placement_current.json",
        _PLACEMENT_COLUMNS,
        {"source": PlacementSource},
        _PLACEMENT_RENAMED,
    ),
    ProposedPlacement: _Table(
        "placement_proposal.json",
        _PLACEMENT_COLUMNS,
        {"source": PlacementSource},
        _PLACEMENT_RENAMED,
    ),
    TargetPlacement: _Table("placement_target.json", _PLACEMENT_COLUMNS, {"source": PlacementSource}),
    Reorganisation: _Table(
        "reorganisation.json",
        {
            "started_at": "TIMESTAMP",
            "table_records": "INTEGER",
            "to_move": "INTEGER",
            "moved": "INTEGER",
            "rounds_done": "INTEGER",
            "taken_in_round": "INTEGER",
            "on_table": "INTEGER[]",
            "set_aside": "INTEGER[]",
            "left_out": "INTEGER[]",
        },
    ),
}


def _encode(value: Any) -> Any:
    """Turn a domain value into something DuckDB can bind as a parameter."""
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, datetime):
        return value.isoformat(sep=" ")
    if isinstance(value, date):
        return value.isoformat()
    if is_dataclass(value):
        return {key: _encode(item) for key, item in asdict(value).items()}
    if isinstance(value, (list, tuple)):
        return [_encode(item) for item in value]
    return value


def _sql_string(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


def _swap_in(temporary: Path, target: Path) -> None:
    """Put a freshly written file in the place of the old one.

    On Windows the swap is refused while something else — a virus scanner,
    typically — has the file open for a moment, so it is tried a few times.
    """
    for attempt in range(SWAP_ATTEMPTS):
        try:
            os.replace(temporary, target)
            return
        except PermissionError:
            if attempt == SWAP_ATTEMPTS - 1:
                raise
            time.sleep(0.05 * (attempt + 1))


# What took a while to work out, per data directory: see JsonStore.remembered.
_remembered: dict[Path, dict[str, tuple[tuple, Any]]] = {}


# One writer at a time per data directory, whichever store it writes through: see
# JsonStore.together. The app runs as one process with several threads, so a lock in memory is
# enough. Re-entrant, as what is saved together is saved one by one within it.
_writing: dict[Path, threading.RLock] = {}


def _write_lock(data_dir: Path) -> threading.RLock:
    return _writing.setdefault(data_dir.resolve(), threading.RLock())


class JsonStore:
    """Reads and writes each entity's JSON file in a data directory.

    Args:
        data_dir: The data directory.
    """

    def __init__(self, data_dir: str | Path) -> None:
        self.data_dir = Path(data_dir)
        self._write_lock = _write_lock(self.data_dir)
        self._connection = duckdb.connect()
        self._id_marks: dict[str, int] | None = None

    def save[T](self, entity: type[T], items: Iterable[T]) -> None:
        """Overwrite the entity's file with exactly these items.

        Args:
            entity: The kind of item.
            items: All items of that kind.
        """
        with self._write_lock:
            self._save(entity, items)

    def _save(self, entity: type, items: Iterable) -> None:
        """Write the file; only while holding the lock."""
        table = _TABLES[entity]
        rows = [{name: _encode(getattr(item, name)) for name in table.columns} for item in items]
        if "id" in table.columns:
            # Before anything is staged: recording the mark is a save of its own.
            self._remember_ids(entity, table, max((row["id"] for row in rows), default=0))
        columns = ", ".join(f'"{name}" {kind}' for name, kind in table.columns.items())
        self._connection.execute(f"CREATE OR REPLACE TEMP TABLE staging ({columns})")
        # Hand all rows to DuckDB as one JSON parameter: binding each value
        # separately costs seconds for a full collection.
        self._connection.execute(
            "INSERT INTO staging SELECT row.* FROM (SELECT unnest(from_json(?, ?)) AS row)",
            [json.dumps(rows), json.dumps([table.columns])],
        )

        self.data_dir.mkdir(parents=True, exist_ok=True)
        target = self.data_dir / table.filename
        # Write next to the target and swap, so a crash never leaves a half-written file.
        temporary = target.with_suffix(".json.tmp")
        self._connection.execute(
            f"COPY staging TO {_sql_string(temporary.as_posix())} (FORMAT JSON, ARRAY true)"
        )
        _swap_in(temporary, target)

    def next_id(self, entity: type, items: Iterable) -> int:
        """An id for a new item, given the items there are now: one that was never used before.

        An id is never handed out twice, not even after the item that had it is removed — a saved
        version, a location rule or a link may still name it, and would otherwise end up pointing at
        something else.

        Args:
            entity: The kind of item.
            items: The items of that kind there are now.

        Returns:
            The id.
        """
        marked = self._marks().get(_TABLES[entity].filename, 0)
        return max(marked, max((item.id for item in items), default=0)) + 1

    def _marks(self) -> dict[str, int]:
        if self._id_marks is None:
            self._id_marks = {mark.name: mark.last_id for mark in self.load(_IdMark)}
        return self._id_marks

    def _remember_ids(self, entity: type, table: _Table, highest: int) -> None:
        """Keep the highest id of an entity on record, before its file is overwritten."""
        # Another store may have written since this one read the marks.
        self._id_marks = None
        marks = self._marks()
        known = marks.get(table.filename)
        if known is None and self.exists(entity):
            # No mark yet: what the file holds until now counts too, as an item may be leaving it.
            known = self.query(f'SELECT max("id") FROM {self.relation(entity)}')[0][0]
        last = max(known or 0, highest)
        if last != marks.get(table.filename):
            marks[table.filename] = last
            self.save(_IdMark, [_IdMark(name, last_id) for name, last_id in sorted(marks.items())])

    def remembered[T](self, key: str, work: Callable[[], T]) -> T:
        """What takes a while to work out, worked out again only when the data or settings changed.

        The answer is shared by everyone who asks, so it is not to be changed: never use this for
        what is loaded in order to be saved again.

        Args:
            key: What is being asked for.
            work: Works it out.

        Returns:
            The answer.
        """
        files = [*self.data_dir.glob("*.json"), self.data_dir / "config.yaml"]
        signature = tuple(sorted((path.name, path.stat().st_mtime_ns, path.stat().st_size) for path in files if path.exists()))
        known = _remembered.setdefault(self.data_dir, {})
        # The signature is taken before the work: what changes meanwhile is worked out again.
        if key not in known or known[key][0] != signature:
            known[key] = (signature, work())
        return known[key][1]

    def load[T](self, entity: type[T]) -> list[T]:
        """Read all items of the entity; a file that doesn't exist yet yields none.

        Args:
            entity: The kind of item.

        Returns:
            The items.
        """
        table = _TABLES[entity]
        if not self.exists(entity):
            return []
        rows = self._connection.execute(f"SELECT * FROM {self.relation(entity)}").fetchall()
        return [self._decode(entity, table, row) for row in rows]

    def exists(self, entity: type) -> bool:
        """Whether the entity's file has been written.

        Args:
            entity: The kind of item.

        Returns:
            True when it has.
        """
        return (self.data_dir / _TABLES[entity].filename).exists()

    @contextmanager
    def together(self, *entities: type) -> Iterator[None]:
        """Changes to these entities that stand or fall together: a failure undoes them all.

        The files are one per entity and have no transactions, so a change saved to one and failing
        before the next would leave half of it. Each file is remembered as it is, and should
        anything in the block fail, put back exactly so — or removed again, if it was not there —
        before the error goes on.

        No other request writes or removes a file meanwhile, so putting the files back never undoes
        what another saved. Reading is not held up. Hold the proposal before this, never within
        (see shelving.placing), or two requests could wait for each other for good.

        Args:
            entities: The kinds of item the block changes.

        Returns:
            A context in which the changes stand or fall together.

        Raises:
            BaseException: Whatever the block raised, once the files are put back.
        """
        with self._write_lock:
            paths = [self.data_dir / _TABLES[entity].filename for entity in dict.fromkeys(entities)]
            before = {path: path.read_bytes() if path.exists() else None for path in paths}
            try:
                yield
            except BaseException:
                for path, data in before.items():
                    if data is None:
                        path.unlink(missing_ok=True)
                    else:
                        partial = path.with_name(path.name + ".part")
                        partial.write_bytes(data)
                        partial.replace(path)
                raise

    def remove(self, entity: type) -> None:
        """Delete the entity's file, if it was written.

        Args:
            entity: The kind of item.
        """
        with self._write_lock:
            (self.data_dir / _TABLES[entity].filename).unlink(missing_ok=True)

    def relation(self, entity: type) -> str:
        """The SQL table expression that reads the entity's file, for use in queries.

        Args:
            entity: The kind of item.

        Returns:
            The expression.
        """
        table = _TABLES[entity]
        path = self.data_dir / table.filename
        if not path.exists():
            # Nothing of this kind was saved yet: an empty table with the same columns,
            # so a query that joins it finds no rows instead of failing.
            columns = ", ".join(
                f'CAST(NULL AS {kind}) AS "{name}"' for name, kind in table.columns.items()
            )
            return f"(SELECT {columns} WHERE false)"
        return self._read(table, path)

    @staticmethod
    def _read(table: _Table, path: Path) -> str:
        kinds = dict(table.columns)
        kinds.update({old: table.columns[new] for new, old in table.renamed.items()})
        columns = ", ".join(f"{_sql_string(name)}: {_sql_string(kind)}" for name, kind in kinds.items())
        file = f"read_json({_sql_string(path.as_posix())}, format = 'array', columns = {{{columns}}})"
        if not table.renamed:
            return file
        selected = ", ".join(
            f'coalesce("{name}", "{table.renamed[name]}") AS "{name}"' if name in table.renamed
            else f'"{name}"'
            for name in table.columns
        )
        return f"(SELECT {selected} FROM {file})"

    def query(self, sql: str, parameters: list | None = None) -> list[tuple]:
        """Run a read query; refer to entities through relation().

        Args:
            sql: The query.
            parameters: Its parameters.

        Returns:
            The rows.
        """
        return self._connection.execute(sql, parameters or []).fetchall()

    def _snapshot_path(self, name: str) -> Path:
        """The file of a saved version.

        Its name is a plain file name — letters, digits, "-" and "_" — and the path stays inside the
        folder of versions; anything else is refused, as a name can come from a request.
        """
        if not _SNAPSHOT_NAME.fullmatch(name):
            raise ValueError(f"Not a name of a saved version: {name!r}")
        folder = os.path.normpath(self.data_dir / SNAPSHOT_DIR)
        path = os.path.normpath(os.path.join(folder, name + ".json"))
        if not path.startswith(folder + os.sep):
            raise ValueError(f"Not a name of a saved version: {name!r}")
        return Path(path)

    def save_snapshot(self, name: str) -> Path:
        """Keep a copy of the current placement as a saved layout version.

        Args:
            name: The version's name.

        Returns:
            Its file.
        """
        target = self._snapshot_path(name)
        target.parent.mkdir(parents=True, exist_ok=True)
        with self._write_lock:
            shutil.copyfile(self.data_dir / _TABLES[Placement].filename, target)
        return target

    def snapshots(self) -> list[str]:
        """The names of the saved layout versions, oldest first.

        Returns:
            The names.
        """
        return sorted(path.stem for path in (self.data_dir / SNAPSHOT_DIR).glob("*.json"))

    def load_snapshot(self, name: str) -> list[Placement]:
        """The placements of a saved layout version.

        Args:
            name: The version's name.

        Returns:
            The placements.
        """
        table = _TABLES[Placement]
        path = self._snapshot_path(name)
        rows = self._connection.execute(
            f"SELECT * FROM {self._read(table, path)}"
        ).fetchall()
        return [self._decode(Placement, table, row) for row in rows]

    def snapshot_is_current(self, name: str) -> bool:
        """Whether a saved version is exactly the current layout.

        Args:
            name: The version's name.

        Returns:
            True when it is.
        """
        current = self.data_dir / _TABLES[Placement].filename
        saved = self._snapshot_path(name)
        if not (current.exists() and saved.exists()):
            return False
        # Compared by content, not by bytes: an older version may still carry the old column names.
        return current.read_bytes() == saved.read_bytes() or (
            self.load(Placement) == self.load_snapshot(name)
        )

    def clear_snapshots(self) -> None:
        """Remove all saved layout versions."""
        shutil.rmtree(self.data_dir / SNAPSHOT_DIR, ignore_errors=True)

    @staticmethod
    def _decode[T](entity: type[T], table: _Table, row: tuple) -> T:
        values = dict(zip(table.columns, row))
        for name, decoder in table.decoders.items():
            if values[name] is not None:
                values[name] = decoder(values[name])
        return entity(**values)
