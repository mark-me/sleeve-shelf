---
icon: lucide/between-horizontal-start
---

# Making room on a full shelf

| Release | Status | Issue | Related |
| ------- | ------ | ----- | ------- |
| [v0.13.0](../roadmap.md#v0130) | Done | [#142](https://github.com/mark-me/sleeve-shelf/issues/142) | [The sorting](sorting.md#confirmation), [Move](move.md) |

## Why

A new album gets a suggested spot between two others. When that shelf is full, the app says by how much, and leaves it there. To make room you move albums by hand and work out yourself which, or make a proposal for the whole collection because of one record.

## What you see

With a suggested spot on a full shelf, the app offers to make room: it names the few albums to move to the shelf next to it, and where they go. Look at it, and carry it out or not. The new album then stands in its spot, and the order of the shelves is what it was.

## Rules

- Only albums at the start or the end of a shelf move, to the end or the start of the neighbouring shelf in the row, so the order of the albums stays the same.
- When the neighbour has no room either, its albums move on in the same way, until a shelf has room.
- It moves at most as many albums as fit on the table, the setting for reorganising. Beyond that the app offers a proposal instead.
- No shelf gets fuller than its width, or than it is now when it holds more than that already: such a shelf is not emptied along the way.
- A shelf may be filled to its full width: the room a proposal leaves free on each shelf is there for new purchases, and is not kept here.
- Of the ways there are, the one that moves the fewest albums is offered.
- A shelf without a width takes no part. When albums stand on it, nothing is passed on beyond it either: that would change their order. A showcase and a cabinet kept outside the sorting are left alone.
- An album bound to a cabinet by a location rule does not leave it.
- When widths are estimated, the offer says so: the shelf may have room after all.
- Nothing moves until the owner says so ([D4](../decisions.md#d4)), and a version from before is kept. When the shelves changed since the offer was shown, nothing moves and the new offer is shown.
- **Make room…** stands with the spot on the album's page; in the lists of albums to place only with a measured shelf, as an estimate says little there.
- When no shelf that can be reached has room, the app says so and offers a proposal instead.

## Not included

- Making room for several albums at once.
- Making room at one of the other spots, in a cluster the styles point to as well: give the artist that cluster first.
- Sorting anything better along the way: that is what a proposal is for.

## Open questions

None left. Decided by Mark on 2026-12-23: the limit of a table full, and using the room a proposal leaves free. The feature turns an earlier choice around: [the sorting](sorting.md#confirmation) says that the app does not offer to make room, as moving albums is what a proposal is for. One record should not take a proposal for the whole collection. That page says so now.

## Done when

- [x] A suggested spot on a full shelf offers the fewest albums to move, and where to
- [x] Carrying it out keeps the order of the albums and saves a version first
- [x] Tests cover a full neighbour, a location rule, a showcase, a shelf without a width, and no room anywhere
- [x] The user guide and the changelog describe it
