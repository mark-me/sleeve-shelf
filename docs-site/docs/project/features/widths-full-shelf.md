---
icon: lucide/ruler-dimension-line
---

# Widths from a full shelf

| Release | Status | Issue | Related |
| ------- | ------ | ----- | ------- |
| [v0.13.0](../roadmap.md#v0130) | Done | [#139](https://github.com/mark-me/sleeve-shelf/issues/139) | [Album widths](album-widths.md), [Widths and measuring](../../user/widths.md) |

## Why

An album's width is estimated from its format, with figures that are the same for everyone until changed under Settings. How thick records are differs per collection, and the only way to find better figures now is to work them out by hand. Figures that are off make a proposal leave out albums that would fit, or put more on a shelf than it holds.

## What you see

At a shelf you measured and that is really full, you say so. The app compares the shelf's width with the estimates of the albums on it, and shows what the album-width figures would become. Accept them, and every estimate follows; or leave the figures as they are.

## Rules

- Only a shelf with a measured width counts, not one with a width estimated from a workbook.
- The shelf is taken as it stands in the app. Before anything is worked out, the screen says how many albums the app has on it, so a layout that is behind shows.
- An album with a measured width counts with that width. What is left of the shelf is divided over the estimated albums.
- **One factor scales all three figures**: per disc, for 180 gram, and for a gatefold. A full shelf is one measurement, which cannot tell them apart.
- The figures are rounded down to thousandths of a centimetre, and an album's estimate is kept as precisely, so a shelf that is just full does not come out too full.
- A shelf is refused, with the reason, when it holds a box set or bundle that is not measured yet, when it is a showcase, when no album on it is estimated, or when its measured albums alone take its width.
- More full shelves make the figures better: all shelves said to be full count together.
- Which shelves are full is not kept, but chosen each time: it stops being true once an album is moved.
- Nothing changes until the owner accepts the figures. They are the settings that exist already, and can be changed there afterwards. When the shelves or the figures changed since they were shown, nothing changes and the new ones are shown.

## Not included

- Other default figures: they stay as they are, a first guess for everyone.
- Figures per shelf or per cabinet.
- Seeing by itself that a shelf is full.

## Open questions

None left. Decided by Mark on 2026-12-23: one factor for all three figures, and a shelf's being full is not kept.

## Done when

- [x] A measured shelf can be said to be full, and the app shows what the album-width figures become
- [x] Nothing changes until the figures are accepted; then every estimate is worked out again
- [x] A shelf it cannot be worked out from is refused, with the reason
- [x] Tests cover one shelf, several shelves, albums with a measured width, and the shelves that are refused
- [x] The user guide and the changelog describe it
