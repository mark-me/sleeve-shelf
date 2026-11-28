# How the sorting works

The app follows the way a collection is sorted on real shelves: related music together, older artists first, and an artist's records never scattered.

```mermaid
flowchart TD
    A[Cluster<br/><small>in the order you set</small>] --> B[Era band<br/><small>the decade the artist started</small>]
    B --> C[Artist or family<br/><small>in your order; a new one by name</small>]
    C --> D[Album<br/><small>in your order; a new one by year, then title</small>]
```

## 🧩 Clusters

A **cluster** is a group of artists that belong together by sound. You name the clusters and set their order across the shelves on the **Clusters** screen; related clusters follow each other, such as the jazz clusters. Each artist belongs to exactly one cluster.

For a new artist the app **proposes** a cluster:

1. the cluster of the artists Discogs closely connects it to — its other names, or a band of its own;
2. otherwise the cluster most of its albums' Discogs styles point to.

A proposed cluster is marked *proposed* until you confirm it; the artists to check are listed under **Artists → To check**.

When a new purchase makes an artist's styles point to another cluster than the one it stands in, the app says so and waits: **Move** the artist, or **Keep** it where it is. Nothing moves by itself.

To move a **whole cluster** or **family** at once, use **Move…** on its page, which opens the [Move](shelves.md#move) screen.

## 👪 Artist families

A **family** keeps an artist's other names, bands and side projects together as one unit. The app suggests families:

- **from the names** — *Chet Baker* gathers *Chet Baker Quartet* and *Chet Baker & Crew*. A name that names several artists, such as *Chick Webb And His Orchestra Featuring Ella Fitzgerald*, goes to the one with the most albums in your collection (here Ella Fitzgerald), counted with her family. The suggestion names the others too: **Rather with …** puts it there instead. And if such a name already sits in a family while another family it names has more albums, the app suggests moving it — it never moves it by itself;
- **from Discogs** — an artist under several names, or a person with the bands they are in: *Nick Cave* gathers *Grinderman* and *The Birthday Party*. Someone in more than four bands of your collection is taken to be a sideman, whose bands are not suggested as their family; you can change that number under Settings.

On the **Families** screen you accept a suggestion (leaving out members you don't want), turn it down for good, or make families by hand. *Accept all* asks first how many families it is about to make.

## 🕰️ Era bands and order

An artist's **start year** decides its **era band**: before 1960, the 1960s, and so on to the 2020s and later. The whole catalogue of an artist stays in that band, so reissues and late albums don't scatter it. When the start year is not known, the earliest original release year among its albums stands in; you can always set it on the artist's page.

Within a cluster, artists stand by era band, oldest first. **Within a band, the artists keep the order they stand in on your shelves now**, and so do an artist's own albums: that order is yours — related artists side by side, albums by title if that is how you keep them — and the app doesn't overrule it. Only an artist or album that stands nowhere yet goes by the rule: artists alphabetically by name as written (so *The Stooges* is under T), an artist's albums by original year, then title — placed before the first one on the shelf that the rule puts after it.

## 📐 Filling the shelves

The sorted albums are stood on the shelves as one continuous row, in the order of your cabinets: where one shelf ends, the row runs on to the next. A shelf without a width, a showcase, and a cabinet kept outside the sorting are skipped. What doesn't fit is not forced in: it is left without a place, and the proposal says how many.

Where one shelf ends and the next begins is chosen so that **as many albums as possible stay on the shelf they stand on now**. The order is exactly the same as filling every shelf to the brim; the shelves are just filled less evenly, so that carrying out a proposal takes far fewer records out of the cabinets. And every shelf keeps **10% of its width free** (a setting), so a few new purchases later don't set a whole cabinet moving. The proposal says how many albums go to another shelf and about how many **rounds of a table full** that is — how many records fit on your table is a setting too. With widths that are still estimates, the shelves are usually too full to leave much choice: measuring them is what lets this keep albums in place.

## 📍 Location rules

A **rule** binds a cluster, a family, an artist or a single album to a cabinet. A proposal places it there and nowhere else, and keeps everything without a rule out of that cabinet. The most specific rule wins: an album's own, then its artist's, its family's, its cluster's.

The **Rules** screen also suggests rules from your layout as it stands: when everything of an artist stands in one cabinet where a proposal would not put it, it suggests binding it there. Nothing is added until you say so.

## 🎛️ The sorting proposal

On the **Proposal** screen you generate a sorted layout. It stands next to your real layout, and nothing on your shelves changes until you carry it out. The screen takes you through three steps:

1. **Look at it**: how many albums move, stay or do not fit, and about how many rounds carrying it out takes. **Browse the proposal** walks it shelf by shelf like your real shelves; below the steps you see what changes per shelf and which albums do not fit.
2. **Adjust it, if you like**: drag albums and blocks in Layout, switched to the proposal, or **move a whole cluster, family or artist** at once on the Move screen, switched to the proposal — only the proposal changes. What should stay so in every proposal belongs in the order of the clusters or a location rule instead. Or change families, clusters, rules or widths and **Generate again**; that starts from your shelves as they are, so changes made by hand to the proposal are lost. **Discard** leaves everything as it was.
3. **Carry it out**: **Reorganise** takes your shelves there step by step (see below); **Accept at once** makes it your layout straight away, for a small change or when you already rearranged the shelves by hand. Either way a version is saved first.

## ♻️ Reorganising

A new layout can mean taking hundreds of records out. **Reorganise** (under Shelves) turns the proposal into steps for your phone, never asking for more records out of the cabinets than fit on your table — 50 by default, a setting.

- **One step at a time**: *take out of* a shelf, with the albums in the order they stand from left to right; or *put on* a shelf, after which album and in which order. Each album shows its cover, artist and title. Tap **Done** and the layout in the app follows, so stopping halfway leaves it right.
- **Rounds** end with an empty table: the moments to stop and go on another day. The screen shows how many albums are in their new place, how many lie on the table, and how many rounds are left.
- **Albums that already stand right are left alone**: only those that change shelf, or stand out of order on their shelf, pass over the table.
- **Changes meanwhile are fine**: place a new purchase or move an album by hand, and the next steps are worked out from the shelves as they stand. A step shown before such a change is not done; the screen says so and shows the plan as it is now.
- **When the table is not enough**, a step asks you to set some albums aside for now — a crate or an empty shelf — and a later step takes them back. Albums the new layout has no room for are kept apart and end up without a place.
- **End the reorganisation** at any time: what you ticked off stands, the rest stays where it is.

## 🆕 New purchases

You don't need a new proposal for every record you buy. A new album gets a **suggested spot** in your shelves as they stand: next to the artist's other albums, or among the artists of the same era in its cluster. Find it under **Unplaced**, or on the Dashboard.
