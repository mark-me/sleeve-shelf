---
icon: lucide/map
---

# Roadmap

What comes next, per release. Each line links to its design and its issue; ✅ marks a line on the main branch. What has been released is in the [changelog](changelog.md), ideas not planned yet are under [ideas](ideas.md).

## v0.13.0 · Measured shelves {#v0130}

What the layout needs to work well on the real shelves, and more colour in the app. The work on the layout starts once the shelves are measured; the colours do not wait for that.

- Measure the shelves and tune the width estimates to them · [Design](features/widths-tuned.md) · [#84](https://github.com/mark-me/sleeve-shelf/issues/84)
- ✅ Colour in the app, after the banner and the icon · [Design](features/app-colours.md) · [#131](https://github.com/mark-me/sleeve-shelf/issues/131)

Known issues to settle in this release:

- Decision: the order a proposal gives, once the shelves are measured, and building what is chosen · [#86](https://github.com/mark-me/sleeve-shelf/issues/86)
- ✅ The families from Discogs checked against the collection: a band called after its leader goes with that leader only · [#85](https://github.com/mark-me/sleeve-shelf/issues/85)

## v1.0.0 · Stable {#v100}

A release to rely on: updating keeps everything, the guides say what the app does, and no known issue is left other than those kept on purpose.

- A test that opens the data of every release from v0.11.0 on with the current code · [Design](features/upgrade-test.md) · [#96](https://github.com/mark-me/sleeve-shelf/issues/96)
- The user guide checked against the app · [Design](features/guides-checked.md) · [#97](https://github.com/mark-me/sleeve-shelf/issues/97)

## Ruled out

What the [decisions](decisions.md) rule out on purpose, among others: accounts for visitors ([D1](decisions.md#d1)), clusters made from Discogs styles ([D2](decisions.md#d2)), a database ([D5](decisions.md#d5)), scripts or fonts from a CDN ([D6](decisions.md#d6)) and a service worker ([D7](decisions.md#d7)).
