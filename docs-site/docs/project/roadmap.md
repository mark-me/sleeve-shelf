---
icon: lucide/map
---

# Roadmap

What comes next, per release. Each line links to its design and its issue; ✅ marks a line on the main branch. What has been released is in the [changelog](changelog.md), ideas not planned yet are under [ideas](ideas.md).

## v1.0.0 · Stable {#v100}

A release to rely on: updating keeps everything, the guides say what the app does, and no known issue is left other than those kept on purpose.

- ✅ A test that opens the data of every release from v0.11.0 on with the current code · [Design](features/upgrade-test.md) · [#96](https://github.com/mark-me/sleeve-shelf/issues/96)
- ✅ The user guide checked against the app · [Design](features/guides-checked.md) · [#97](https://github.com/mark-me/sleeve-shelf/issues/97)
- ✅ The feature pages checked against the app · [Design](features/guides-checked.md) · [#163](https://github.com/mark-me/sleeve-shelf/issues/163)
- ✅ Screenshots and help that follow the theme · [Design](features/theme-in-the-guide.md) · [#157](https://github.com/mark-me/sleeve-shelf/issues/157)

Known issues to settle in this release:

- ✅ Texts in the app that say something else than it does · [#153](https://github.com/mark-me/sleeve-shelf/issues/153)
- ✅ A field for an album's original year on its Manage tab, to fill it in or correct it · [#154](https://github.com/mark-me/sleeve-shelf/issues/154)
- ✅ Artists shown without Discogs' number behind their name · [#155](https://github.com/mark-me/sleeve-shelf/issues/155)
- ✅ What visitors see of Discogs' images, and the covers in the guide's screenshots · [#101](https://github.com/mark-me/sleeve-shelf/issues/101)

## Ruled out

What the [decisions](decisions.md) rule out on purpose, among others: accounts for visitors ([D1](decisions.md#d1)), clusters made from Discogs styles ([D2](decisions.md#d2)), a database ([D5](decisions.md#d5)), scripts or fonts from a CDN ([D6](decisions.md#d6)) and a service worker ([D7](decisions.md#d7)).
