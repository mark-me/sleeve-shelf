---
icon: lucide/rocket
---

# Starting: a workbook or an empty collection

| Release | Status | Issue | Related |
| ------- | ------ | ----- | ------- |
| [v0.1.0](../changelog.md#v010) | Released | — | [User guide](../../user/getting-started.md) |

## Why

The cabinets were laid out by hand before the app existed, so the first need is to bring that layout in and browse it; a user without a workbook starts from Discogs and the shelves instead. Guidance is meant for people who are not technical.

## What you see

The [user guide](../../user/getting-started.md) describes it as its user meets it.

## Rules

### The wizard

Two strictly linear flows: bringing a layout in, and setting up the sorting. Once a flow is completed, the screens it unlocks are freely navigable.

Before there is a collection, the menu of the welcome, upload and preview pages holds no screens, as they would lead back to the wizard. It holds the help, which opens at the first start in the user guide, the choice of language, and the login when a password is set.

### First use

1. **Welcome/intro** — offers two ways in: upload a layout workbook (the steps below), or **start without a workbook**. The second begins an empty collection and opens the Dashboard, whose "Towards a new layout" list then leads the way: enter the cabinets and shelves, take over the collection from Discogs, and generate a proposal (see Sorting setup). On an empty collection every screen opens, and the Dashboard marks taking over the collection and entering shelves as still to do
2. **Initial load** — explanation of the expected workbook (sheets and columns), upload, then a preview: the locations and shelves found, record counts per shelf, and the number of unplaced albums (see [Initial load](#initial-load)); nothing needs to be configured
3. **Done** — the layout is written to `placement_current.json` and saved as the first version in `placements/`; the app opens on Browse/Search

### Sorting setup

Started from the regular app once the user wants a generated layout. The Dashboard lists these steps under **Towards a new layout** (see [Dashboard](dashboard.md)); none is locked, and each can be repeated. A user without a spreadsheet gets here from the welcome step by starting without a workbook (see First use).

1. **Bring the collection up to date** — on the [Discogs](discogs.md) screen: set the personal access token once, then one round, a sync, takes the vinyl of the collection over and fetches styles, original years, tracklists and pictures, with its progress shown; it can be stopped and goes on where it was. A CSV export of the collection can be imported instead, after a preview. After an initial load the albums from the workbook are linked to their Discogs releases, and uncertain matches wait to be confirmed (see [Loading a workbook](#initial-load))
2. **Artist families** (optional) — go through the suggested ones (see [Artist families](families.md))
3. **Artists** — check the cluster and start year of the artists whose cluster is only proposed (see [Artists](artists.md))
4. **Clusters** — put them in the order of the shelves (see [Clusters](clusters.md))
5. **Cabinets and shelves** — enter them, or after an initial load review and complete them, and measure the shelves (see [Cabinets, shelves and measuring](cabinets-shelves.md))
6. **Location rules** (optional) — bind what has to stand in a certain cabinet (see [Location rules](location-rules.md))
7. **A sorting proposal** — shown next to the current layout, to look at and adjust by hand. After an initial load this is optional: the loaded layout stays in place until the user accepts a proposal (see [The sorting proposal](proposal.md))
8. **Carry it out** — step by step with [Reorganise](reorganising.md), or accepted at once, which makes it the layout and saves it as a version in `placements/`. Clusters the engine proposed are recorded as unconfirmed (see [the sorting](sorting.md#confirmation))

Entering the cabinets and shelves comes before a first proposal, which skips a shelf without a width; without a workbook it can be done first.

### Loading a workbook {#initial-load}

The first thing a new installation does: seed the collection and its layout directly from a spreadsheet the user has already worked out elsewhere, so the app is browsable without any Discogs data. This is a one-time bootstrap, not a permanent alternative to the sorting engine — a later proposal can still produce a different result.

- **Input**: an XLSX workbook in the shape of `docs/import_example.xlsx`, with Dutch sheet and column names. It needs no Discogs export and no API access. Three sheets are read; any other sheet (e.g. `Toelichting`) is ignored:
  - `Kastindeling` (required) — one row per album-copy. Required columns: `Locatie`, `Vak`, `Cluster`, `Era-band (artiest)`, `Artiest`, `Titel`. Optional, used when present: `Formaat`, `Aantal schijven`, `Sorteerjaar (origineel)`, `Jaarbron`, `Jaar artiest`, `Capaciteit`. All other columns are ignored (`Inhoud van dit vak`, `Label`, `Jaar (Discogs)`, `Breedte-eenheden`, `Opmerking`)
  - `Vakoverzicht` (optional) — one row per shelf: `Locatie`, `Vak`, `Capaciteit`, and `Toegankelijkheid`. Lists every shelf, including empty ones
  - `Nog niet geplaatst` (optional) — albums without a spot: `Cluster`, `Artiest`, `Titel`, `Aantal schijven`
  - A missing required sheet or column stops the upload with a message naming what is missing
- **A later upload only changes the layout.** The first upload loads everything. Once a collection exists, a new workbook is applied as a change of layout only: albums are recognised by artist and title (two pressings of one title by their format) and keep everything known about them — Discogs link, years, styles, family, cluster. Where they stand is taken from the workbook. Albums the workbook no longer lists are kept and become unplaced; albums, artists, cabinets, and shelves that are new are added, the new artists with the cluster, era band, and start year from their rows. Cabinets and shelves are recognised by name and keep what was filled in for them (width, type, row, reachability). Cluster assignments, the cluster order, and families are never changed by an upload. The result is saved as a new version in `placements/`; earlier versions stay valid. Before anything is loaded, the preview names what this would change, recognising the albums as loading does: the albums on a shelf that would lose their place, with the cabinet and shelf each stands on now, in walking order, and the albums that would be added; when neither happens it says so. Nothing is saved until the load is confirmed. The `load` command, for when a browser cannot upload, loads at once and names the same albums afterwards
- **Artists and albums**: each distinct `Artiest` value becomes an Artist, each row an Album — two rows with the same artist and title are two copies, so two Albums. From the row the Album also takes its `format_tokens` (`Formaat` plus `Aantal schijven`) and its original release year (`Sorteerjaar (origineel)`; `0` means unknown), confirmed or not according to `Jaarbron` (see [the sorting](sorting.md#order)). Its width is estimated from the format right away (see [the sorting](sorting.md#placement)). The Artist takes its start year from `Jaar artiest`. `release_id` and styles stay empty until the Discogs matching below
- **Cabinet/Shelf creation**: each distinct `Locatie` becomes a Cabinet, each (`Locatie`, `Vak`) pair a Shelf named after `Vak`, in the order of `Vakoverzicht` (then any pair that only occurs in `Kastindeling`). The reachability score is the leading number of `Toegankelijkheid`. The shelf width is estimated from `Capaciteit`, which counts LP-units rather than cm: units × the base width per disc from the settings (see [the sorting](sorting.md#placement)). Room, shelf type, and layer are not in the workbook and stay empty until completed under Cabinets & shelves
- **Placement**: each `Kastindeling` row becomes an album-level Placement on its shelf (source "initial load"), with the row order within a shelf as the position — the loaded layout mirrors the workbook exactly, which is what Browse/Search then follows
- **Matching to the Discogs export**: the spreadsheet has no `release_id`. Importing the Discogs export links each loaded album to the vinyl release with the same artist and title (ignoring case and spacing); two pressings of one title are told apart by their format. For an album left without a release, the most similar remaining release is only **proposed** (`MatchProposal`, see the [data model](../../developer/data-model.md)) and has to be confirmed by hand — same non-blocking pattern as other confirmations (see [the sorting](sorting.md#confirmation)): the album stays loaded and browsable. Vinyl releases in the export that no loaded album accounts for become new albums without a placement, visible under Unplaced albums. Non-vinyl releases are skipped. Importing the same export again changes nothing
- **Topladers are loaded as they are**: in the workbook an album sits in exactly one place — the rows under `Topladers` do not also appear on another shelf — so they are loaded as Placements on those shelves. Of the `Topladers` shelves `a` and `b` are showcases and `c` is an ordinary shelf; the workbook does not say so, so a shelf becomes a showcase when the user marks it as one under Cabinets & shelves. The albums standing on it are then its sample (see [Showcase](showcase.md))
- **The Cluster column seeds the `Cluster` entity directly** (see the [data model](../../developer/data-model.md)) — each distinct value becomes a Cluster, and each artist gets a confirmed `ArtistClusterAssignment` to the Cluster of its rows (the most frequent one if they differ). Once the albums are matched to Discogs and enriched, their Styles are mapped to these Clusters (see [the sorting](sorting.md#clusters)). This is a natural fit: the spreadsheet's curated cluster names are exactly what the [Clusters](clusters.md) screen lets the user build by hand later — initial load just bootstraps it from work already done
- **The Era band column is stored as the initial per-artist era-band label** — each distinct (Artist, Era band) value becomes an `EraBand` with source "initial load" (see the [data model](../../developer/data-model.md)), and the row's album is linked to it. The workbook's decade labels ("voor 1960", "1990s", …) are the same bands the sorting engine works with (see [the sorting](sorting.md#order))
- **Unplaced albums**: the rows of the `Nog niet geplaatst` sheet are loaded as Albums without a Placement — visible in a dedicated list, not silently dropped, so they can be resolved later (mark as external, free up shelf space, etc.). Locations such as `Overflow` or a not-yet-bought `Nieuwe koffer` are named in `Kastindeling` and are therefore loaded as ordinary Cabinets, exactly as the workbook has them. The load does not recognise them by name: the user marks such a cabinet as kept outside the sorting under Cabinets & shelves
