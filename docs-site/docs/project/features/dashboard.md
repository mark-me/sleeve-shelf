---
icon: lucide/list-todo
---

# Dashboard and unplaced albums

| Release | Status | Issue | Related |
| ------- | ------ | ----- | ------- |
| [v0.1.0](../changelog.md#v010) | Released | — | [User guide](../../user/worklist.md) |

## Why

The owner needs one place that says what waits: albums to place, matches and suggestions to look at, and the way towards a new layout.

## What you see

The [user guide](../../user/worklist.md) describes it as its user meets it.

## Rules

- The overview of the upkeep once a collection is loaded: four tiles — the albums on a shelf out of all albums in the layout, with a bar and how many are without a place; artists; clusters; and cabinets with shelves. Each tile leads to its screen: the albums to Unplaced albums while any are without a place (else to Browse), the others to Artists, Clusters, and Cabinets. Below them, how many singles and EPs are kept outside the layout
- **To place**: the LPs that stand on no shelf yet are listed on the Dashboard itself, with their number — each with its cover, the spot suggested for it (see [the sorting](sorting.md#confirmation)), whether it fits, and a button to put it there. The first three are shown, with a link to the Unplaced albums list for the rest. An album stays in this list until it stands on a shelf, by this button or by hand; the menu shows the same number at Unplaced albums. Putting one there says where it now stands, with a link. **New**: an album a sync or import added carries a "New" pill, with the day it was added, here and in the Unplaced albums list, and comes before the albums that were loaded without a place — so the first ones are the latest purchases. The pill goes with the album leaving the list: once it stands on a shelf it is no longer shown as new
- **Waiting for you** (the open confirmations): Discogs matches to confirm, suggested artist families not yet looked at, artists sorted on a proposed cluster or a year taken from their albums, artists a new purchase points to another cluster, box sets and bundles with only a rough width, albums without a Discogs release, albums no longer in the Discogs collection, location rules the layout suggests, shelves filled beyond their measured width, and LPs without a place — each linking to the screen where it is resolved. Only what is not zero is shown
- **Towards a new layout**: the steps from collection to sorted layout as a numbered list, in the order of the menu, each linking to its screen — bring the collection up to date (Discogs sync), go through the suggested families, check the artists' clusters and start years, put the clusters in order, measure the shelves, pin what has to stand in a certain cabinet (optional), and generate, adjust and accept a proposal. A step that can be counted shows how much is left to do (matches to confirm and releases still to fetch; suggested families; artists to check; shelves without a width or filled beyond it) and is ticked off at zero; the others show what there is (number of clusters, number of rules, whether a proposal is waiting). While the collection holds no albums, the steps for families and artists are neither counted nor ticked off — they show "once there are albums" — since there is nothing to go through yet. No step is compulsory or locked
- Whether a proposal is waiting, and the last saved version with whether the layout has changed since

### Unplaced albums

- **Unplaced albums** — albums without a spot on a shelf (see [Loading a workbook](getting-started.md#initial-load)), so they can be resolved rather than silently dropped. Each LP shows its suggested spot — the shelf, the albums it would stand between, and whether it fits — with a button to put it there; after that the page says where it now stands, with a link. An LP without a spot says why: the artist has no cluster yet, or nothing stands where it could go (see [the sorting](sorting.md#confirmation))

### Settled along the way

- **Placing all at once**: from the Unplaced albums list and the Dashboard, when more than one LP has a spot. One page lists each album at its suggested spot with what that does per shelf; albums can be unticked, and **Place them** stands those ticked at once, worked out anew as one plan, a version from before kept. What it does per shelf is shown for all albums ticked, and does not follow unticking
