---
icon: lucide/footprints
---

# Reorganising

| Release | Status | Issue | Related |
| ------- | ------ | ----- | ------- |
| [v0.11.0](../changelog.md#v0110) | Released | — | [User guide](../../user/proposal.md) |

## Why

With a large collection a new layout means taking almost every record out. Reorganising carries a proposal out a table full at a time, in steps on the phone that can be spread over days.

## What you see

The [user guide](../../user/proposal.md) describes it as its user meets it.

## Rules

- **Reorganising with a table full**: with a large collection a reorganisation now means taking almost every record out — a fresh proposal for the owner's collection leaves 115 of 910 albums on their shelf, moves 371 to another shelf of the same cabinet and 424 to another cabinet, and 17 of 20 shelves lose most of what they hold, mainly because one change near the front pushes everything behind it along. Two parts, the first making the second lighter:
  - **A calmer proposal** (see [the sorting](sorting.md#placement), *Fewer moves*): the order of the albums stays exactly as good, but the boundaries between shelves are chosen so as many albums as possible stay on their shelf, and every shelf keeps some room free; the proposal says what carrying it out takes
  - **A plan to carry it out** (see Reorganisation): accepting a proposal starts a reorganisation — steps on the phone that never take more records out than fit on the table, in rounds that end with an empty table, so it can be spread over days

- **How the plan is worked out** (a heuristic is enough): an album that stands on its new shelf, in the longest run already in the new order there, is not touched; every other album passes over the table once. An album is taken out only when it can go somewhere — first those whose new shelf has room, a handful from one shelf at a time, the room counted down as they are chosen; else those that make room on a shelf the table waits for. Once a table full was taken in a round, only what empties the table is taken still. A shelf counts as at least as wide as what stands on it now and what it will hold, since a width from the workbook is an estimate. Measured on the owner's collection with its estimated widths: 1,030 albums to move, 297 of which the proposal leaves out, in 16 rounds of a table of 50 that each pass 50 to 95 albums through one's hands while never more than 50 lie on the table, and nothing to set aside
- **Changes meanwhile are not blocked**: the steps are worked out anew from the shelves as they stand each time the screen is opened, so a new purchase placed or an album moved by hand meanwhile is simply taken into account. A step ticked off is checked to be the one the plan still starts with; otherwise nothing happens and the screen says the shelves changed
- **A step shows its albums so they are found quickly**: one step at a time, large, with each album's cover, artist and title — for taking out in the order they stand, from left to right; for putting on, after which album and in which order — and below it the rest of the round in short. How many records lie on the table, out of how many, stays in view
- **The calmer proposal** is the proposal: there is no second one next to it. This is about where the shelves are cut, and holds for a strict and a calm proposal alike (see [A strict or a calm proposal](strict-or-calm.md))
- **Accepting a proposal starts a reorganisation**: the proposal becomes a plan of steps instead of the new layout at once — *Reorganise: carry it out step by step* is the first button on the proposal, and starting records the clusters and era bands it was sorted by, as accepting does. Accepting it directly stays possible — *Accept at once*, for a small change, or when the shelves were already rearranged by hand — and ends a reorganisation that runs
- **The table** is a setting: how many records may be out of the cabinets at once, as a number of records (a number, not cm), since that is what can be judged by eye. The plan never asks for more
- **A step** is concrete and is ticked off on the phone: *take out of* a shelf, naming the albums, or *put on* a shelf after a named album, naming the albums
- **Rounds**: steps are grouped into rounds that each end with an empty table — the natural points to stop and go on another day. Progress is kept
- **Order of the work**: a run of shelves that shift along is done from the end of the cabinet where there is room, so hardly anything is held at once; albums that go round in a circle (A to B to C to A) need as much room as the smallest flow in that circle
- **When the table is not enough**: whether there is room elsewhere — an empty crate, an empty shelf — is not known beforehand. The plan asks only when a step needs it: a step *Set aside for now* names the albums that have nowhere to go yet, and a later step takes them back. An album the new layout has no place for is kept apart in a step of its own, and listed among the albums without a place from then on
- **The layout follows each step**: each ticked step updates the layout in the app, so stopping halfway leaves it right. Being findable during a reorganisation is not required, but this costs little
- **Stopping**: a reorganisation can be ended at any time; what was ticked off stands as it is, the rest stays where it was, and albums still on the table or set aside are listed among the albums without a place. A version is saved when it starts. When everything is done the screen says so, and *Finish* ends it
- **The Dashboard** says a reorganisation is running, how many albums are in their new place, and leads to it
- **Small and large changes**: a few new purchases go to their suggested spot as now, and the room left on each shelf takes them in; a new cluster order or a regrouping goes through a calmer proposal and a reorganisation
- **Kept** (see the [data model](../../developer/data-model.md)): the reorganisation, and the layout it takes the shelves to (TargetPlacement); not its steps, which follow from the two and the shelves as they stand

### Settled along the way

- **Reorganising**: the Dutch name *Reorganiseren*, as the setting has; one step shown at a time; a round passes more than a table full through one's hands, as long as no more than a table full lies out at once; an album on the table counts as without a place until it is put back, so the Unplaced list and the menu count include it meanwhile (it lasts a round at most); starting a new reorganisation while one runs takes over what lies on the table and was set aside; the number of rounds to go may change by one along the way, as the plan is worked out anew
