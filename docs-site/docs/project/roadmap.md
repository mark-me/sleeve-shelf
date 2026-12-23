---
icon: lucide/map
---

# Roadmap

What comes next, per release. Each line links to its design and its issue; ✅ marks a line on the main branch. What has been released is in the [changelog](changelog.md), ideas not planned yet are under [ideas](ideas.md).

## v0.13.0 · Calmer proposals {#v0130}

A proposal that asks for no more moving than you want and shows what moves, room for a new record without one, album widths that fit your own records, and more colour in the app.

- ✅ See which albums move in a proposal · [Design](features/proposal-moves.md) · [#141](https://github.com/mark-me/sleeve-shelf/issues/141)
- ✅ Choose between a strict and a calm proposal · [Design](features/strict-or-calm.md) · [#86](https://github.com/mark-me/sleeve-shelf/issues/86)
- ✅ Make room on a full shelf for a new album · [Design](features/make-room.md) · [#142](https://github.com/mark-me/sleeve-shelf/issues/142)
- ✅ Work out the album widths from a full shelf · [Design](features/widths-full-shelf.md) · [#139](https://github.com/mark-me/sleeve-shelf/issues/139)
- ✅ Colour in the app, after the banner and the icon · [Design](features/app-colours.md) · [#131](https://github.com/mark-me/sleeve-shelf/issues/131)

Known issues to settle in this release:

- ✅ The notice and the attribution that the Discogs API terms ask for · [#143](https://github.com/mark-me/sleeve-shelf/issues/143)
- ✅ The families from Discogs checked against the collection: a band called after its leader goes with that leader only · [#85](https://github.com/mark-me/sleeve-shelf/issues/85)

## v1.0.0 · Stable {#v100}

A release to rely on: updating keeps everything, the guides say what the app does, and no known issue is left other than those kept on purpose.

- A test that opens the data of every release from v0.11.0 on with the current code · [Design](features/upgrade-test.md) · [#96](https://github.com/mark-me/sleeve-shelf/issues/96)
- The user guide checked against the app · [Design](features/guides-checked.md) · [#97](https://github.com/mark-me/sleeve-shelf/issues/97)

## Ruled out

What the [decisions](decisions.md) rule out on purpose, among others: accounts for visitors ([D1](decisions.md#d1)), clusters made from Discogs styles ([D2](decisions.md#d2)), a database ([D5](decisions.md#d5)), scripts or fonts from a CDN ([D6](decisions.md#d6)) and a service worker ([D7](decisions.md#d7)).
