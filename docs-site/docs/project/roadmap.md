---
icon: lucide/map
---

# Roadmap

What comes next, per release. Each line links to its design and its issue; ✅ marks a line on the main branch. What has been released is in the [changelog](changelog.md), ideas not planned yet are under [ideas](ideas.md).

## v0.12.0 · Seeing the whole {#v0120}

Working on a proposal with the whole collection in view. Nothing in it waits for measuring.

- ✅ Drag a whole family or cluster in the proposal, with what stands behind moving on through all cabinets · [Design](features/drag-families-clusters.md) · [#83](https://github.com/mark-me/sleeve-shelf/issues/83)
- ✅ Musicians in Connections with their picture · [Design](features/musician-pictures.md) · [#91](https://github.com/mark-me/sleeve-shelf/issues/91)

Known issues to settle in this release:

- ✅ The upload and preview pages of the workbook looked at · [#81](https://github.com/mark-me/sleeve-shelf/issues/81)
- ✅ The menu, with help and language, before there is a collection · [#102](https://github.com/mark-me/sleeve-shelf/issues/102)
- ✅ The errors from reading a workbook or a Discogs export translated · [#103](https://github.com/mark-me/sleeve-shelf/issues/103)
- ✅ The workbook's preview counting the albums that become unplaced and are added · [#104](https://github.com/mark-me/sleeve-shelf/issues/104)
- ✅ The `load` command naming the albums that lost their place or were added · [#112](https://github.com/mark-me/sleeve-shelf/issues/112)
- ✅ The command line saying why it cannot read a file, without a traceback · [#105](https://github.com/mark-me/sleeve-shelf/issues/105)
- ✅ The choices made for dragging families and clusters in the proposal · [#115](https://github.com/mark-me/sleeve-shelf/issues/115)

## v0.13.0 · Measured shelves {#v0130}

What the layout needs to work well on the real shelves. It starts once the shelves are measured.

- Measure the shelves and tune the width estimates to them · [Design](features/widths-tuned.md) · [#84](https://github.com/mark-me/sleeve-shelf/issues/84)

Known issues to settle in this release:

- Decision: the order a proposal gives, once the shelves are measured, and building what is chosen · [#86](https://github.com/mark-me/sleeve-shelf/issues/86)
- The families from Discogs checked against the collection, after a new Discogs round · [#85](https://github.com/mark-me/sleeve-shelf/issues/85)

## v1.0.0 · Stable {#v100}

A release to rely on: updating keeps everything, the guides say what the app does, and no known issue is left other than those kept on purpose.

- A test that opens the data of every release from v0.11.0 on with the current code · [Design](features/upgrade-test.md) · [#96](https://github.com/mark-me/sleeve-shelf/issues/96)
- The user guide checked against the app · [Design](features/guides-checked.md) · [#97](https://github.com/mark-me/sleeve-shelf/issues/97)

## Ruled out

What the [decisions](decisions.md) rule out on purpose, among others: accounts for visitors ([D1](decisions.md#d1)), clusters made from Discogs styles ([D2](decisions.md#d2)), a database ([D5](decisions.md#d5)), scripts or fonts from a CDN ([D6](decisions.md#d6)) and a service worker ([D7](decisions.md#d7)).
