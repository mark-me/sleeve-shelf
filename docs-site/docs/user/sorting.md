---
icon: lucide/arrow-down-a-z
---

# How the sorting works

The app follows the way a collection is sorted on real shelves: related music together, older artists first, and an artist's records never scattered. Having it propose a layout, and carrying that out, is in [The proposal and reorganising](proposal.md).

This is also the page of **Organise**, where you decide what the sorting goes by. Its tabs each have a part here: **Artists** and **Clusters** under [Clusters](#clusters), **Families** under [Artist families](#artist-families), and **Rules** under [Location rules](#location-rules).

```mermaid
flowchart TD
    A[Cluster<br/><small>in the order you set</small>] --> B[Era band<br/><small>the decade the artist started</small>]
    B --> C[Artist or family<br/><small>in your order; a new one by name</small>]
    C --> D[Album<br/><small>in your order; a new one by year, then title</small>]
```

## 🧩 Clusters

A **cluster** is a group of artists that belong together by sound. You name the clusters and set their order across the shelves on the **Clusters** screen; related clusters follow each other, such as the jazz clusters. Each artist belongs to exactly one cluster. Two clusters that turn out to be one: tick them and press **Merge**, and their artists, styles and location rules come together in the one with the most albums.

For a new artist the app **proposes** a cluster:

1. the cluster of the artists Discogs closely connects it to — its other names, or a band of its own;
2. otherwise the cluster most of its albums' Discogs styles point to. A cluster's page lists the styles that point to it, and lets you point one to another cluster.

A proposed cluster is marked *proposed* until you confirm it; the artists to check, also those without a start year of their own, are listed under **Artists → To check**.

When a new purchase makes an artist's styles point to another cluster than the one it stands in, the app says so and waits: **Move** the artist, or **Keep** it where it is. Nothing moves by itself.

To move a **whole cluster** or **family** at once, use **Move…** on its page, which opens the [Move](shelves.md#move) screen.

## 👪 Artist families

A **family** keeps an artist's other names, bands and side projects together as one unit. The app suggests families:

- **from the names** — *Chet Baker* gathers *Chet Baker Quartet* and *Chet Baker & Crew*. A name that names several artists, such as *Chick Webb And His Orchestra Featuring Ella Fitzgerald*, goes to the one with the most albums in your collection (here Ella Fitzgerald), counted with her family. The suggestion names the others too: **Rather with …** puts it there instead. And if such a name already sits in a family while another family it names has more albums, the app suggests moving it — it never moves it by itself;
- **from Discogs** — an artist under several names, or a person with the bands they are in: *Nick Cave* gathers *Grinderman* and *The Birthday Party*. Someone in more than four bands of your collection is taken to be a sideman, whose bands are not suggested as their family; you can change that number under Settings. A band named after its leader, such as *The Oscar Peterson Trio*, is only suggested with that leader, not with someone else who played in it.

On the **Families** screen you accept a suggestion (leaving out members you don't want), turn it down for good, or make families by hand. *Accept all* asks first how many families it is about to make.

## 🕰️ Era bands and order

An artist's **start year** decides its **era band**: before 1960, the 1960s, and so on to the 2020s and later. The whole catalogue of an artist stays in that band, so reissues and late albums don't scatter it. When the start year is not known, the earliest original release year among its albums stands in; you can always set it on the artist's page.

Within a cluster, artists stand by era band, oldest first. **Within a band, the artists keep the order they stand in on your shelves now**, and so do an artist's own albums: that order is yours — related artists side by side, albums by title if that is how you keep them — and the app doesn't overrule it. Only an artist or album that stands nowhere yet goes by the rule: artists alphabetically by name as written (so *The Stooges* is under T), an artist's albums by original year, then title — placed before the first one on the shelf that the rule puts after it.

## 📐 Filling the shelves

This is how a **strict** proposal fills the shelves; a **calm** one does the same within each cabinet, and leaves every album in its own ([The proposal](proposal.md#the-sorting-proposal)). The sorted albums are stood on the shelves as one continuous row, in the order of your cabinets: where one shelf ends, the row runs on to the next. A shelf without a width, a showcase, and a cabinet kept outside the sorting are skipped. What doesn't fit is not forced in: it is left without a place, and the proposal says how many.

Where one shelf ends and the next begins is chosen so that **as many albums as possible stay on the shelf they stand on now**. The order is exactly the same as filling every shelf to the brim; the shelves are just filled less evenly, so that carrying out a proposal takes far fewer records out of the cabinets. And every shelf keeps **10% of its width free** (a setting), so a few new purchases later don't set a whole cabinet moving. The proposal says how many albums go to another shelf and about how many **rounds of a table full** that is — how many records fit on your table is a setting too. With widths that are still estimates, the shelves are usually too full to leave much choice: measuring them is what lets this keep albums in place.

## 📍 Location rules

A **rule** binds a cluster, a family, an artist or a single album to a cabinet. A proposal places it there and nowhere else. The rule does not reserve the cabinet: the room left there is filled with the rest of your albums, in their order. A cabinet that should hold only what you put there is better kept outside the sorting, under Cabinets & shelves. The most specific rule wins: an album's own, then its artist's, its family's, its cluster's.

The **Rules** screen also suggests rules from your layout as it stands: when everything of a cluster, family or artist stands in one cabinet where a proposal would not put it, it suggests binding it there; the same for an album kept apart from its artist's others. Nothing is added until you say so.

## 🆕 New purchases

You don't need a new proposal for every record you buy. A new album gets a **suggested spot** in your shelves as they stand: next to the artist's other albums, or among the artists of the same era in its cluster. Find it under **Unplaced**, or on the Dashboard. When the shelf is full, the app can [make room](worklist.md#making-room-on-a-full-shelf) by passing a few albums on to the shelves next to it.
