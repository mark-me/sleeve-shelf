---
icon: lucide/ruler-dimension-line
---

# Widths tuned to the real shelves

| Release | Status | Issue | Related |
| ------- | ------ | ----- | ------- |
| [v0.13.0](../roadmap.md#v0130) | Planned | [#84](https://github.com/mark-me/sleeve-shelf/issues/84) | [Widths and measuring](../../user/widths.md), [Filling the shelves](../../user/sorting.md#filling-the-shelves) |

## Why

How many records fit on a shelf comes from two estimates: the shelf's width, taken from the workbook's LP-units, and each album's width, worked out from its format. Neither was checked against the real shelves. The shelf widths come out too narrow, so a proposal leaves some 300 albums out, and with shelves that tight it can keep few albums where they stand.

## What you see

Every shelf has a measured width. An album's estimated width comes close to what it takes on the shelf, so a measured shelf that the app calls full is full. The top-loaders hold as much as they really do. A new proposal, made with these widths, places the albums that fit and keeps more of them where they stand.

## Rules

- The album-width figures are checked once, by hand: a few shelves that are really full are measured, and the figures that fit them are worked out on a copy of the data.
- The album-width figures stay settings: 0.5 cm per disc, 0.15 cm more per disc for 180 gram, 0.2 cm once for a gatefold. Only their defaults change, to what the measurements show.
- Once a shelf is measured, the workbook's LP-units no longer count for it. The workbook counts a double album as 1.4 units, the app as two discs; on a measured shelf that difference is gone.
- Each top-loader of the showcase is 35 cm wide, and shelves `a` and `b` of *Topladers* are marked as showcase.
- A showcase may be filled to 60% of its width, a setting, tuned to how the top-loaders leaf.

## Not included

- Measuring the albums one by one: a box set or bundle keeps its own measured width, as now.
- A different way of estimating widths.
- A figure in the app that compares a full shelf with the estimates of what stands on it.

## Open questions

None left: the album-width figures are checked by hand, once (decided by Mark on 2026-12-16). Whether 60% suits the top-loaders is a measurement, under Done when.

## Done when

- [ ] Every shelf is measured
- [ ] The top-loaders have their width and are marked as showcase
- [ ] A few shelves that are really full are measured, and the album-width figures worked out from them on a copy of the data; the defaults are changed where they are off
- [ ] The showcase fill is checked against the top-loaders
- [ ] A new proposal is made with the measured widths, and how many albums it leaves out and keeps in place is recorded
