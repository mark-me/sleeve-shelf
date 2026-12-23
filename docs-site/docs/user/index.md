---
icon: lucide/book-open
---

# User guide

Sleeve & Shelf keeps track of where every record in your collection stands, and helps you decide where it *should* stand. This guide follows the menu of the app, in four parts:

- **Start**: [getting it running](getting-started.md), and [I want to…](how-to.md), the shortest way for what you do most.
- **Looking things up**: a page for each screen of the first block of the menu, from [Home](home.md) to [Statistics](statistics.md).
- **Managing the collection**: a page for each section under *Manage*, from the [Worklist](worklist.md) to [Settings](settings.md). Shelves has two pages besides its own, [the proposal](proposal.md) and [widths](widths.md); Organise is [How the sorting works](sorting.md).
- **Keeping it running**: [Backup and updating](backup.md), and [Troubleshooting](troubleshooting.md) for when something does not work.

## 🗺️ The sections

Each section of the menu opens on its first screen; the other screens of a section are tabs at the top of the page.

The menu has two blocks. The first is for looking things up and finding something to play; the second, under **Manage**, is for keeping the collection up to date. Visitors see only the first.

| Section | Screens | What you do there | In this guide |
| --- | --- | --- | --- |
| **Home** | Home | Search, and find something to play | [Home](home.md) |
| **Browse / Search** | Browse / Search | Walk along your shelves, or search by artist, album or song | [Browsing and searching](browsing.md) |
| **Connections** | Connections | See how the artists hang together | [Connections](connections.md) |
| **Statistics** | Statistics | See who and what keeps coming back | [Statistics](statistics.md) |
| *Manage* | | | |
| **Worklist** | Dashboard · Unplaced | See what is waiting for you and the steps towards a new layout; place the albums without a spot | [Worklist](worklist.md) |
| **Shelves** | Layout · Move · Proposal · Reorganise · Showcase · Versions · Cabinets | Rearrange the shelves, move an album, artist, family or cluster at once, let the app propose a layout, carry it out step by step, manage top-loaders, go back to an earlier layout, describe your cabinets | [Your shelves](shelves.md), [The proposal and reorganising](proposal.md), [Widths and measuring](widths.md) |
| **Organise** | Artists · Families · Clusters · Rules | Decide what belongs together and where: an artist's cluster and start year, which artists stand together, the order of the clusters, and fixed places | [How the sorting works](sorting.md) |
| **Discogs** | Discogs sync | Bring the collection in from Discogs, and fetch styles, years and covers | [Discogs](discogs.md) |
| **Settings** | Settings | Width estimates, room and table size, the Discogs token, your password, light or dark, the language | [Settings](settings.md) |

A number next to a section or tab tells you how many things wait there for a decision — matches to confirm, suggested families, albums without a place, shelves that are too full.

The **?** beside the tabs opens the part of this guide about the screen you are on; **Help** at the end of the menu opens the guide itself.

## 🔁 A typical round

```mermaid
flowchart LR
    A[Buy a record] --> B[Sync with Discogs]
    B --> C[Fetch styles and years]
    C --> D{New artist?}
    D -- yes --> E[Check its cluster<br/>and start year]
    D -- no --> F[Put it at its<br/>suggested spot]
    E --> F
    F --> G[Browse your shelves]
    G -. now and then .-> H[Generate a proposal<br/>and carry it out]
```

Most days you only browse. After buying records you sync, and each new album gets a suggested spot among the albums already on your shelves. Once in a while — after many purchases, or a new cabinet — you let the app propose a whole new layout and compare it with what you have.

## 💡 Words used in this guide

Cluster
:   A group of artists that belong together by sound, such as *Jazz: Hard Bop* or *Slowcore / Lo-fi Indiefolk*. You name them; Discogs styles only suggest which cluster a new artist belongs in.

Era band
:   The decade an artist started in: before 1960, 1960s, …, 2020s and later. Within a cluster, artists stand by era band.

Family
:   An artist's other names, bands and side projects that stand together as one: *Chet Baker*, *Chet Baker Quartet* and *Chet Baker & Crew*.

Location rule
:   A fixed place: a cluster, family, artist or album that always goes in a certain cabinet.

Showcase
:   A top-loader shelf that holds a sample of an artist's albums, facing front.

Proposal
:   A sorted layout the app worked out. It stands next to your real layout until you carry it out, accept it at once, or discard it.
