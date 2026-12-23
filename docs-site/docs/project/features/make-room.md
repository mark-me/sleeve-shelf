---
icon: lucide/between-horizontal-start
---

# Making room on a full shelf

| Release | Status | Issue | Related |
| ------- | ------ | ----- | ------- |
| [v0.13.0](../roadmap.md#v0130) | Planned | [#142](https://github.com/mark-me/sleeve-shelf/issues/142) | [The sorting](sorting.md#confirmation), [Move](move.md) |

## Why

A new album gets a suggested spot between two others. When that shelf is full, the app says by how much, and leaves it there. To make room you move albums by hand and work out yourself which, or make a proposal for the whole collection because of one record.

## What you see

With a suggested spot on a full shelf, the app offers to make room: it names the few albums to move to the shelf next to it, and where they go. Look at it, and carry it out or not. The new album then stands in its spot, and the order of the shelves is what it was.

## Rules

- Only albums at the start or the end of a shelf move, to the end or the start of the neighbouring shelf in the row, so the order of the albums stays the same.
- When the neighbour has no room either, its albums move on in the same way, until a shelf has room.
- Of the ways there are, the one that moves the fewest albums is offered.
- A shelf without a width takes no part. A showcase and a cabinet kept outside the sorting are left alone.
- An album bound to a cabinet by a location rule does not leave it.
- When widths are estimated, the offer says so: the shelf may have room after all.
- Nothing moves until the owner says so ([D4](../decisions.md#d4)), and a version from before is kept.
- When no shelf that can be reached has room, the app says so and offers a proposal instead.

## Not included

- Making room for several albums at once.
- Sorting anything better along the way: that is what a proposal is for.

## Open questions

- **It turns an earlier choice around.** The page on [the sorting](sorting.md#confirmation) says that the app does not offer to make room, as moving albums is what a proposal is for. The reason to reconsider: one record should not take a proposal for the whole collection. That page changes once this is built.
- **How many albums may it move at most?** Recommended: as many as fit on the table, the setting for reorganising. Beyond that a proposal is the better way.
- **Is the room a proposal leaves free on each shelf kept here too?** Recommended: no, that room is there for new purchases.

## Done when

- [ ] A suggested spot on a full shelf offers the fewest albums to move, and where to
- [ ] Carrying it out keeps the order of the albums and saves a version first
- [ ] Tests cover a full neighbour, a location rule, a showcase, a shelf without a width, and no room anywhere
- [ ] The user guide and the changelog describe it
