---
icon: lucide/ruler-dimension-line
---

# Widths from a full shelf

| Release | Status | Issue | Related |
| ------- | ------ | ----- | ------- |
| [v0.13.0](../roadmap.md#v0130) | Planned | [#139](https://github.com/mark-me/sleeve-shelf/issues/139) | [Album widths](album-widths.md), [Widths and measuring](../../user/widths.md) |

## Why

An album's width is estimated from its format, with figures that are the same for everyone until changed under Settings. How thick records are differs per collection, and the only way to find better figures now is to work them out by hand. Figures that are off make a proposal leave out albums that would fit, or put more on a shelf than it holds.

## What you see

At a shelf you measured and that is really full, you say so. The app compares the shelf's width with the estimates of the albums on it, and shows what the album-width figures would become. Accept them, and every estimate follows; or leave the figures as they are.

## Rules

- Only a shelf with a measured width counts, not one with a width estimated from a workbook.
- The shelf is taken as it stands in the app. Before anything is worked out, the screen says how many albums the app has on it, so a layout that is behind shows.
- An album with a measured width counts with that width. What is left of the shelf is divided over the estimated albums.
- A shelf is refused, with the reason, when it holds a box set or bundle that is not measured yet, when it is a showcase, or when no album on it is estimated.
- More full shelves make the figures better: all shelves said to be full count together.
- Nothing changes until the owner accepts the figures. They are the settings that exist already, and can be changed there afterwards.

## Not included

- Other default figures: they stay as they are, a first guess for everyone.
- Figures per shelf or per cabinet.
- Seeing by itself that a shelf is full.

## Open questions

- **One factor or separate figures?** There are three figures: per disc, for 180 gram, and for a gatefold. A full shelf gives one measurement, which cannot tell them apart. Recommended: one factor that scales all three.
- **Is a shelf's being full kept?** It stops being true once an album is moved. Recommended: not kept, but chosen each time the figures are worked out.

## Done when

- [ ] A measured shelf can be said to be full, and the app shows what the album-width figures become
- [ ] Nothing changes until the figures are accepted; then every estimate is worked out again
- [ ] A shelf it cannot be worked out from is refused, with the reason
- [ ] Tests cover one shelf, several shelves, albums with a measured width, and the shelves that are refused
- [ ] The user guide and the changelog describe it
