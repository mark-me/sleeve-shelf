---
icon: lucide/database
---

# Data model

## 🗃️ Entities

Overview of the persisted entities and their relations; the lists below are authoritative for the details. Solid lines are plain foreign keys. Dashed lines are either polymorphic references (a LocationRule target — each row points at exactly one of the connected entities) or lookups by Discogs ID into the enrichment cache. There is no separate entity for what a showcase shows: an album on display simply has its Placement on a showcase shelf.

```mermaid
erDiagram
    AliasGroup |o--o{ Artist : "groups"
    Artist ||--o{ Album : "has"
    Artist ||--o{ EraBand : "is split into"
    EraBand |o--o{ Album : "contains"
    Album }o--o{ "Style" : "tagged with"
    Cluster ||--o{ "Style" : "groups"
    Artist ||--o| ArtistClusterAssignment : "has cluster"
    Cluster |o--o{ ArtistClusterAssignment : "assigned to"
    Cabinet ||--o{ Shelf : "has"
    Cabinet ||--o{ LocationRule : "mandatory cabinet of"
    Cabinet ||--o{ RuleSuggestionDismissal : "turned down for"
    Shelf ||--o{ Placement : "holds"
    Shelf ||--o{ ProposedPlacement : "would hold"

    Artist |o..o{ LocationRule : "target"
    AliasGroup |o..o{ LocationRule : "target"
    Cluster |o..o{ LocationRule : "target"
    Album |o..o{ LocationRule : "target"

    Album ||--o| Placement : "stands at"
    Album ||--o| ProposedPlacement : "would stand at"
    Shelf ||--o{ TargetPlacement : "will hold"
    Album ||--o| TargetPlacement : "goes to"

    ReleaseEnrichment |o..o{ Album : "release_id"
    MasterEnrichment |o..o{ Album : "master_id"
    MasterEnrichment |o..o{ ReleaseEnrichment : "master_id"
    ArtistEnrichment |o..o{ Artist : "discogs_artist_id"
    Album ||--o| MatchProposal : "proposed for"
    Album ||--o| AlbumListening : "listened to via"
    Artist ||--o| FamilyDismissal : "turned down as anchor"
    Artist ||--o{ UnrelatedArtists : "not related by name"

    Artist {
        int id PK
        string name
        int alias_group_id FK "nullable"
        int start_year "nullable"
        int discogs_artist_id "nullable, set by a sync"
        string picture_file "the user's own picture; nullable"
    }
    AliasGroup {
        int id PK
        string label
    }
    Album {
        int id PK
        int artist_id FK
        string title
        int release_id "Discogs, from CSV; nullable until matched"
        int master_id "Discogs, fetched"
        int original_release_year "fetched via master"
        object format_tokens "parsed from CSV Format"
        float computed_width_cm "nullable until matched"
        float manual_width_cm "nullable, overrides computed"
        bool width_confirmed
        list style_ids FK
        int era_band_id FK "nullable"
        string cover_url "small cover image at Discogs, set by a sync"
        string cover_image_url "large cover image at Discogs, set by a sync"
        string own_cover_file "the user's own cover; nullable"
        bool original_year_confirmed
        bool left_discogs "release no longer in the Discogs collection"
        bool kept_after_discogs "kept although it left Discogs; not asked about again"
        bool new_purchase "added to an artist with a confirmed cluster; not yet weighed against it"
        date added_on "day a sync or import added it; nullable"
    }
    "Style" {
        int id PK
        string name "from Discogs"
        int cluster_id FK
    }
    Cluster {
        int id PK
        string name
        int position "place in the cluster sequence"
    }
    ArtistClusterAssignment {
        int artist_id PK, FK
        int cluster_id FK
        bool confirmed
    }
    EraBand {
        int id PK
        int artist_id FK
        string label "decade band"
        int position "order within the artist"
        string source "algorithm or initial load"
    }
    Cabinet {
        int id PK
        string name
        string location "room, nullable"
        int position "order of the cabinets"
        bool outside_sorting "left as it is by a proposal"
    }
    Shelf {
        int id PK
        int cabinet_id FK
        string name "label within the cabinet"
        float width_cm "nullable"
        string type "top-loader or front-loader, nullable"
        string layer "top or bottom, nullable"
        int reachability_score "nullable"
        bool is_showcase "top-loaders only; holds a sample, kept by a proposal"
        int position "order within the cabinet"
        bool width_measured "the width was measured, not estimated"
    }
    LocationRule {
        int id PK
        string target_type "artist, alias group, cluster or album"
        int target_id FK
        int cabinet_id FK
        string note
    }
    Placement {
        int album_id FK
        int shelf_id FK
        int position "order within the shelf"
        string source "algorithm, manual or initial load"
    }
    ProposedPlacement {
        int album_id FK
        int shelf_id FK
        int position "order within the shelf"
        string source "algorithm, manual or initial load"
    }
    TargetPlacement {
        int album_id FK
        int shelf_id FK
        int position "order within the shelf"
        string source "algorithm, manual or initial load"
    }
    Reorganisation {
        datetime started_at
        int table_records "records out at once"
        int to_move "albums to move at the start"
        int moved
        int rounds_done
        int taken_in_round
        int_list on_table "albums out, not yet put"
        int_list set_aside "albums put elsewhere for now"
        int_list left_out "albums without a place in the new layout"
    }
    RuleSuggestionDismissal {
        string target_type "artist, alias group, cluster or album"
        int target_id FK
        int cabinet_id FK
    }
    ReleaseEnrichment {
        int release_id PK
        list styles "style names"
        int master_id
        int year
        datetime fetched_at
        list tracklist "position, title, duration, writers; null: fetched before tracklists were kept"
        list credits "discogs_artist_id, name, role, tracks; null: fetched before credits were kept"
        list labels "discogs_label_id, name, catalogue_number; null: fetched before labels were kept"
    }
    AlbumListening {
        int album_id PK, FK
        datetime checked_at "when Deezer was last searched"
        int deezer_album_id "nullable: none found"
        string deezer_title "nullable"
        string deezer_artist "nullable"
        string deezer_cover "nullable"
        bool turned_down "the user said it is another album"
        list video_titles "nullable until Discogs was asked"
        list video_urls "nullable until Discogs was asked"
    }
    MatchProposal {
        int album_id FK
        int release_id
        string artist
        string title
        float score
        object format_tokens "format of that release"
        string cover_url "small cover of that release, from a sync; nullable"
        string cover_image_url "large cover of that release; nullable"
    }
    FamilyDismissal {
        int anchor_artist_id PK, FK
    }
    UnrelatedArtists {
        int one PK, FK
        int other PK, FK
    }
    MasterEnrichment {
        int master_id PK
        int original_release_year
        datetime fetched_at
    }
    ArtistEnrichment {
        int discogs_artist_id PK
        string image_url "picture at Discogs, nullable"
        string thumb_url "150 px, nullable"
        datetime fetched_at
        list member_ids "Discogs ids of a band's members; nullable"
        list group_ids "Discogs ids of the bands a person is in; nullable"
        list alias_ids "Discogs ids of the artist's other names; nullable"
    }
    MusicianEnrichment {
        int discogs_artist_id PK
        string image_url "picture at Discogs, nullable"
        string thumb_url "150 px, nullable"
        datetime fetched_at
        list member_ids "Discogs ids of a band's members; nullable"
        list group_ids "Discogs ids of the bands a person is in; nullable"
        list alias_ids "Discogs ids of the artist's other names; nullable"
    }
```

The core of it:

- An **Artist** has **Albums**, belongs to one **Cluster** through an **ArtistClusterAssignment** (confirmed, or proposed by the app), and optionally to an **AliasGroup** — a family.
- A **Cabinet** has **Shelves**. A **Placement** stands an album on a shelf at a position; a **ProposedPlacement** does the same for a proposal waiting for a decision. While a proposal is carried out step by step, a **Reorganisation** keeps the table, the progress and what lies out, and its **TargetPlacements** the layout it goes to; the steps themselves are worked out each time (`sorting/reorganising.py`).
- A **LocationRule** binds a cluster, family, artist or album to a cabinet.
- **ReleaseEnrichment**, **MasterEnrichment**, **ArtistEnrichment** and **MusicianEnrichment** (a musician without an album of their own, looked up for the bands they are in) cache what the Discogs API returned, so it is never fetched twice. A release's **tracklist** is kept in its ReleaseEnrichment and searched from there (`BrowseQueries.search` unnests it); null marks a record from before tracklists were kept, which the fetch run asks for again for its tracklist alone. Each track carries its **writers** (Discogs artist ids; null for a track from before they were kept, which brings its release back into the fetch run the same way); Connections uses them to tell songs of the same title apart (`network.collection_songs`). A release's **credits** keep everyone it credits, whatever the role (null for a record from before, fetched again the same way); `network.on_the_record` chooses who counts as on the record for Connections. Its **labels** are those of this pressing, fetched the same way.

## 📇 Fields

Every entity with its fields; the lists are authoritative for the details.

**Core entities**

- **Artist**: id, name (as Discogs has it, with its number where it has one; `shown_names` gives what the screens show), alias_group_id (nullable), `start_year` (nullable — the year the artist began, which decides its era band; see [the sorting](../project/features/sorting.md#order)), `discogs_artist_id` (nullable — the artist on Discogs, set by a sync: the artist most of its linked releases are credited to, counting only releases credited to a single artist), `picture_file` (nullable — the file name of a picture the user added, kept in `artist_pictures/` in the data directory; it is shown instead of the picture from Discogs)
- **AliasGroup**: id, label — an artist family: the Artists pointing at it stand together as one unit 
- **FamilyDismissal**: anchor artist id — a suggestion the user turned down, so it is not made again: for a new family the artist it would be named after, for an addition to an existing family each artist that would be added
- **UnrelatedArtists**: two artist ids, the lower first — artists the owner says are not related, though one name stands inside the other. The name then makes no tie, suggests no family and lends no picture. What Discogs lists is not touched. Cleared with a new layout workbook, as the artist ids change
- **Album**: id, artist_id, title, Discogs `release_id` (from CSV; nullable — an album seeded by the initial load has only artist and title until it is matched to Discogs, and the same holds for its `format_tokens` and computed width), Discogs `master_id` (fetched), original release year (fetched via master), `format_tokens` (parsed from the CSV `Format` field — disc count, 180-gram, gatefold, compound/`Box` flag, and other qualifiers), computed width (cm, derived from `format_tokens` for simple formats — see [the sorting](../project/features/sorting.md#placement)), `manual_width_cm` (nullable — set by hand for compound/box formats, overrides the computed value when present), `width_confirmed` (bool — false for compound formats until manually set), list of styles (fetched via release), `era_band_id` (nullable — the EraBand this album falls in, see Sorting/clustering below; empty until a proposal is generated or an initial load is done), `cover_url` (the address of the release's small cover image at Discogs, set by a sync; empty until the first sync), `cover_image_url` (the address of the same cover as a large image, set by the same sync; only used to enlarge the cover on the album's page), `original_year_confirmed` (bool — true when the year is known to be the original rather than a pressing's, so enrichment leaves it alone; see [the sorting](../project/features/sorting.md#order)), `left_discogs` (bool — true when the last sync or import no longer found the album's release in the Discogs collection; set again at every sync or import), `kept_after_discogs` (bool — true when the user said they still have an album that left Discogs, so it is not asked about again; cleared when the release is back in the collection), `new_purchase` (bool — true for an album a sync or import added to an artist whose cluster was already confirmed, until a decision on that artist's cluster is taken; it is what a cluster shift is worked out from, see [the sorting](../project/features/sorting.md#confirmation)), `added_on` (date, nullable — the day a sync or import added the album; empty for an album that came with the workbook, and for every album added before 2026-10-12, when this was first kept) `own_cover_file` (nullable): a cover the user added, which goes before Discogs' own.
- **Style**: id, name (from Discogs), `cluster_id` — the Cluster this Style points to; set the first time the Style is seen, user-remappable afterward 
- **Cluster**: id, name — a user-curated group of artists, decoupled from Discogs' own style taxonomy; seeded by the initial load, can be renamed or merged on the Clusters screen. `position` is its place in the curated sequence of clusters

**Discogs enrichment cache** (avoids re-fetching on every import/wizard run)

- **ReleaseEnrichment**: release_id, styles, master_id, year (the release's own year — the original year when there is no master), fetched_at, tracklist (the songs on the release, each with position, title and duration as Discogs lists them; empty when Discogs lists none, null for a record fetched before tracklists were kept, which the next fetch asks for again for its tracklist alone; each song also with its **writers** the Discogs artist ids its credits name as writer, composer or lyricist, from the track's own credits and the release's for the tracks they name; empty when Discogs names no one, null for a song fetched before writers were kept, whose release the next fetch asks for again for its tracklist alone), credits (everyone the release credits, for the release or for a track, whatever the role: Discogs artist id, name, role as Discogs words it, and the tracks it is for; empty when Discogs lists none, a name without a Discogs page left out, null for a record fetched before credits were kept, which the next fetch asks for again for its tracklist and credits alone), labels (the record labels of this pressing, with their Discogs id and catalogue number, so they come with the same fetch; empty when Discogs lists none, null for a record fetched before labels were kept)
- **MasterEnrichment**: master_id, original_release_year, fetched_at
- **ArtistEnrichment**: discogs_artist_id, image_url (the artist's picture at Discogs, in full), thumb_url (the same at 150 px), fetched_at, `member_ids`, `group_ids`, `alias_ids` (the Discogs ids of the band's members, of the bands a person is in, and of the artist's other names — Discogs lists these in the same artist lookup; the lists also hold artists that are not in the collection; null for a record cached before these were kept, which is fetched again once) — cached result of a Discogs artist lookup. An artist Discogs has no picture of is cached too, with both addresses empty, so it is not looked up again
- **MusicianEnrichment**: the same fields as an ArtistEnrichment, for a musician without an album who is a point in Connections; kept in `discogs_musicians.json`, apart from the artists, so that it bears on no family, cluster or artist's picture. Only its `group_ids` (the bands the musician is tied to) and its picture (stored with the artists' pictures, and shown on the musician's own point) are used
- **AlbumListening**: album_id, checked_at, `deezer_album_id`, `deezer_title`, `deezer_artist`, `deezer_cover` (the album found at Deezer by artist and title, or none), `turned_down` (the user said the album found is another one; Deezer is not asked again for it), `video_titles` and `video_urls` (the videos Discogs lists for the album's release; null until asked) — kept in `listening.json`, so an album's page asks Deezer and Discogs only once. The previews themselves are never kept: their addresses expire
- **MatchProposal**: album_id, release_id, artist, title and format of that release, score, `cover_url` and `cover_image_url` (the covers of that release when the proposal comes from a sync, so that confirming the match gives the album its cover at once; empty for a proposal from an export) — an uncertain link between a loaded album and a Discogs release, waiting for confirmation (see [Loading a workbook](../project/features/getting-started.md#initial-load)); not a cache record, but it lives alongside them

**Sorting/clustering**

- **ArtistClusterAssignment**: artist_id, cluster_id (the artist's cluster — curated, or proposed from its albums' Styles), confirmed (bool) — distinguishes a proposed cluster from a confirmed one. An artist without an assignment has no cluster yet and gets one proposed. An artist that forms a cluster of its own  simply has an ordinary Cluster named after it; there is no separate "standalone" marker
- **EraBand**: id, artist_id, label, position (order of the band within the artist's timeline), source (algorithm vs. initial load) — one band of an artist's discography; albums point at their band via `era_band_id`. The label is the decade band (e.g. "1990s" — see [the sorting](../project/features/sorting.md#order)); an initial load stores the workbook's own labels as-is. Era bands are persisted, so the bands seeded by an initial load are kept until a proposal is accepted; accepting renews them, one band per artist, since a band is the decade of the artist's start year

**Storage structure**

- **Cabinet**: id, name, location (room; nullable — not known after an initial load), `position` (its place in the order the cabinets are walked), `outside_sorting` (bool; a sorting proposal leaves the cabinet as it is — see [the sorting](../project/features/sorting.md#placement))
- **Shelf**: id, cabinet_id, name (the label of the shelf within its cabinet, e.g. "a"), width (cm), type (top-/front-loader), layer, reachability score, is_showcase (bool), width_measured (bool: the width was measured; false for a width that is an estimate, as every width from the workbook is — and for a shelf saved before this was kept). Width, type, layer, and reachability are nullable: a shelf seeded by the initial load has only a name (and a reachability score when the workbook gives one) until it is completed in the storage structure. `position` is its place among the shelves of its cabinet
- **LocationRule**: id, target (`artist_id`, `alias_group_id`, `cluster_id`, **or `album_id`**), mandatory cabinet_id, note — always created manually. The `album_id` level is a specific-title exception: it detaches one release from its artist's normal placement (breaking the "artist stays together" rule in [the sorting](../project/features/sorting.md#clusters)) without affecting the rest of that artist's catalog — needed for cases like a single boxset or compilation that lives in external storage while the rest of the artist stays in the main cabinet
- **RuleSuggestionDismissal**: target (as for a LocationRule), cabinet_id — a suggested location rule the user turned down, so it is not suggested again. It points at its target and cabinet the way a LocationRule does

**Placement**

- **Placement**: album_id, shelf_id, order position within the shelf, source (algorithm proposal, manually overridden, or initial load) — this is the one, canonical location, consuming shelf width . **A placement is always of one album**: the initial load, a proposal, and a move in Layout all place single albums, which is what lets an artist run on across shelves and one title be moved on its own. Until October 2026 the model also allowed a placement for a whole artist or era band; nothing ever wrote one, and that was removed. Files from before then name the album as `unit_id` and are still read
- **ProposedPlacement**: the same fields as a Placement — where an album would stand in the sorting proposal that is waiting. Kept in a file of its own next to the current layout until the proposal is accepted, when it becomes the Placements, or discarded 
- **TargetPlacement**: the same fields as a Placement — where a running reorganisation takes an album: the proposal it carries out, kept from when it started
- **Reorganisation**: the one reorganisation that runs, if any — when it started, the table it keeps to, how many albums had to move then and have reached their new place since, the rounds done and how many albums were taken out in the round at hand, the albums on the table and set aside, and those the new layout has no place for. Its steps are not kept: they are worked out each time from the shelves as they stand
- **Showcase**: not an entity. A shelf marked `is_showcase` holds a sample, and an album on display has its one Placement there — it stands in the top-loader, not on the artist's shelf, so nothing is counted twice and no room is kept free for it elsewhere. The earlier design, a `ShowcaseFeature` pointing at a Placement elsewhere, was dropped: albums are exchanged one for one between the showcase and the shelf, so both always hold as many albums as before

## 💾 Files on disk

Everything lives in the data directory (`SLEEVE_SHELF_DATA_DIR`, default `data`):

| File or folder | Holds |
| --- | --- |
| `artists.json`, `albums.json`, `clusters.json`, `cluster_assignments.json`, `alias_groups.json`, `era_bands.json`, `styles.json`, `cabinets.json`, `shelves.json`, `location_rules.json` | One file per entity, a JSON array with one object per line — readable and diffable by hand |
| `placement_current.json` | Where every album stands now |
| `placement_proposal.json` | A proposal waiting for a decision; removed when accepted or discarded |
| `reorganisation.json`, `placement_target.json` | A reorganisation that runs, and the layout it goes to; removed when it ends |
| `match_proposals.json` | Links to Discogs releases waiting to be confirmed |
| `family_dismissals.json`, `rule_suggestion_dismissals.json`, `unrelated_artists.json` | Suggestions turned down, and artists said not to be related |
| `placements/` | Saved versions of the layout, one full snapshot per file |
| `listening.json` | Where an album can be listened to: its album at Deezer, its release's videos on Discogs |
| `discogs_releases.json`, `discogs_masters.json`, `discogs_artists.json`, `discogs_musicians.json` | The Discogs cache — hours of fetching at Discogs' rate limit; never delete it |
| `covers/albums/`, `covers/artists/` | Images stored by the fetch run |
| `covers/recognition.npz` | What sleeves are recognised by; worked out again when removed |
| `artist_pictures/`, `album_covers/` | Pictures and covers the user added; never touched by a sync |
| `id_marks.json` | The highest id ever handed out per entity |
| `config.yaml` | Settings, the Discogs token, the hash of the owner's password and the login key; never committed |
| `session_key` | Signs the owner's login; made once |

**`artist_pictures/`** holds the pictures of artists the user added (see Artists screen), per artist the picture as uploaded, named after the artist's id and a hash of the contents, and next to it its small copy (`….thumb.jpg`). These are the user's own: no sync or fetch run touches them

**`covers/`** holds in two folders, `covers/albums/` and `covers/artists/` (images stored before that stood together in `covers/` and are moved into their folder when the app starts, without fetching anything again — a file no album or artist points to any more stays where it is): the album covers and artist pictures downloaded from Discogs, one JPEG per image, named after a hash of the image's address (so an image with a new address is a new file). An image Discogs no longer has is marked by an empty `.missing` file and not asked for again

## 🦆 DuckDB as the read/write layer

`JsonStore` (in `persistence/store.py`) reads each file with DuckDB's `read_json()` and an explicit column schema per entity, and writes it with `COPY … TO`, first to a temporary file that is then swapped in. The read queries behind Browse — shelves in walking order, the albums of a shelf, search, how full each shelf is — run as SQL directly on the JSON files. The sorting itself is not SQL: it is plain Python on domain objects.

!!! warning "`save` rewrites the whole file"
    Load the list, change it, save the list. And a query that reads several entity files fails while one of them doesn't exist yet: check `store.exists(...)` first.

## 🔢 Ids are never reused

A new item gets its id from `store.next_id(Entity, items)` — never from "highest + 1". Saved versions name albums and shelves by id, and location rules name their target and cabinet by id; a reused id would make an old version put a new album on a removed album's spot. The highest id ever given out per kind is kept in `id_marks.json`.

## 🧰 Adding a field

A new field on an entity goes in three places:

1. the dataclass in `domain/`;
2. its column list in `persistence/store.py` (`_TABLES`), with a decoder if it is not a plain type;
3. this page: the field list and the Mermaid diagram.

Data saved before the field existed has no value for it: decide what that means (for example in `__post_init__`), so old files keep loading.
