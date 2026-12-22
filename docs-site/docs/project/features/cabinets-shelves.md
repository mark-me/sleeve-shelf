---
icon: lucide/library
---

# Cabinets, shelves and measuring

| Release | Status | Issue | Related |
| ------- | ------ | ----- | ------- |
| [v0.1.0](../changelog.md#v010) | Released | — | [User guide](../../user/widths.md) |

## Why

How many records fit, and in which order the shelves are walked, comes from the cabinets and shelves as entered here.

## What you see

The [user guide](../../user/widths.md) describes it as its user meets it.

## Rules

- Lists every cabinet (name, room, and whether it is kept outside the sorting) with its shelves: name, type, row, width, filled width, number of albums, reachability, and showcase flag. A column that no shelf has filled in (type, row, reachability, showcase) is left out. On a phone the table keeps shelf, width, filled width and the arrows; the shelf's name opens it for editing
- Cabinets and shelves can be added and edited. A shelf is edited on its own page: name, width in cm, type (top-/front-loader), row (top/bottom), reachability (a whole number, 1 being the easiest to reach), and showcase — which only a top-loader can be. Type, row, width, and reachability may be left empty when not known yet
- **Filled width** is the summed width of the albums standing on the shelf. **Measured or estimated**: per shelf the user ticks "I measured this width". An estimated width is shown as ≈ — every width from the workbook starts that way (see [the sorting](sorting.md#placement)). A filled width above a measured width is marked in red and counts as waiting (Dashboard, menu); above an estimate it is only greyed, since it mostly says the shelf needs measuring. A suggested spot for an album says the same: over a measured width in red, over an estimate plainly. A shelf added by hand starts ticked, as it is usually measured when entered; clearing the width clears the tick
- **Outside the sorting**: a cabinet is edited on its own page — name, room, and a switch that keeps it outside the sorting (see [the sorting](sorting.md#placement)). Its shelves stay ordinary shelves everywhere else: they are browsed, searched, and filled by hand like any other, and Browse/Search says on such a shelf that it is outside the sorting
- A shelf can only be removed once it holds no albums, a cabinet once it has no shelves — nothing is ever unplaced as a side effect of tidying the structure
- **Measure shelves**: a page of its own, reached from this screen, to enter the inside widths standing at the cabinets with a phone
- **Order**: cabinets, and the shelves within a cabinet, stand in an order the user sets with up/down arrows. It is the order in which they are walked — by previous/next shelf in Browse/Search and by a sorting proposal, which fills the shelves in this order. Until moved, they keep the order they were added in; new cabinets and shelves are added at the end

### Measure shelves

- **Measure shelves**: the widths from the workbook are estimates that come out too narrow, so a proposal leaves some 300 albums out and a reorganisation starts by keeping them apart. Measuring 24 shelves one form at a time is slow at the cabinet, so one page lists every shelf in walking order, per cabinet — top-loaders and showcases too, and cabinets kept outside the sorting, marked as such. Each shelf shows its width, measured or an estimate (≈), what it holds and the room left or how much too full it is, and a field for its **inside width in cm** (the inside measure, not a number of records). Saving records the width as measured; the row says the new room straight away, the count of shelves measured goes up, and the next shelf's field is ready to type in, without the page loading again — without script the page saves and comes back to that shelf. A decimal comma is accepted. Below the list, **Make a new proposal** uses the widths as they are then

### Settled along the way

- **Measured shelf widths**: a shelf added by hand starts as measured; only shelves over a measured width count as waiting, so the 23 shelves over their workbook estimate do not; a showcase's warning goes by its width whether measured or not
