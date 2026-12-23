---
icon: lucide/scale-3d
---

# A strict or a calm proposal

| Release | Status | Issue | Related |
| ------- | ------ | ----- | ------- |
| [v0.13.0](../roadmap.md#v0130) | Done | [#86](https://github.com/mark-me/sleeve-shelf/issues/86) | [The sorting proposal](proposal.md), [The sorting](sorting.md), [Reorganising](reorganising.md) |

## Why

Most of the moving a proposal asks for comes from the order of the albums, not from where the shelves are cut. The further the shelves stand from the order of the sorting, the more records have to come out. In the collection the app is tried on, 666 of 1,108 albums stand in the order a proposal gives, so some 440 have to move however the shelves are cut. How much moving a stricter order is worth differs per owner.

## What you see

When making a proposal you choose how closely it keeps to the shelves as they stand: **strict**, the whole collection sorted over all cabinets, or **calm**, each album in its own cabinet and sorted within it. The proposal says which of the two it is, and how many albums move.

## Rules

- **Strict** is what a proposal did before there was a choice.
- **Calm** leaves each album in the cabinet it stands in. Within a cabinet it sorts as strict does: by cluster, era band, family or artist. What is spread over several cabinets stays spread.
- A location rule goes before staying put: what it binds to another cabinet goes there, in both.
- In a calm proposal an album that no longer fits in its cabinet goes to the first cabinet with room. Only when there is none, it does not fit.
- An album that stands nowhere yet goes, in a calm proposal, to the cabinet where most albums of its artist or family stand, else most of its era in its cluster, else most of its cluster. It takes the room left: no album that stands there makes way for it.
- Both keep as many albums as possible on their shelf when the shelves are cut.
- **The choice is made each time**, also for *Generate again*. The last one is ticked, and nothing is made until the owner presses the button. The first time that is strict.
- Dragging in a calm proposal keeps to it: what a dragged block pushes on stays in its cabinet while there is room.

## Measured

Tried on copies of a real collection and of the example workbook, with 10% of each shelf left free. The widths from the workbook are estimates that come out too narrow; wider shelves stand in for measured ones. How many albums stay on their shelf:

| Shelves | Collection, strict | Collection, calm | Workbook, strict | Workbook, calm |
| ------- | ------------------ | ---------------- | ---------------- | -------------- |
| As estimated | 97 of 1,108 | 407 | 102 of 1,103 | 448 |
| 25% wider | 219 | 759 | 259 | 881 |
| 50% wider | 444 | 1,015 | 566 | 1,014 |

The first idea for calm was to let go of the era bands. That kept hardly any more albums in place (457 instead of 444 with shelves 50% wider): most albums out of order stand in a cabinet of their own on purpose, apart from their cluster. Both are the layout of one owner; other collections may differ.

## Not included

- A scale with steps between the two.
- Two proposals next to each other: there is one at a time, as before.

## Open questions

None left: what calm does, and that the last choice is remembered but confirmed each time, was decided by Mark on 2026-12-23.

## Done when

- [x] What calm lets go of is decided
- [x] A proposal can be made strict or calm, and says which it is
- [x] On the example workbook, a calm proposal moves fewer albums than a strict one, and the difference is recorded
- [x] Tests cover both, with clusters, families, location rules and albums that stand nowhere yet
- [x] The user guide and the changelog describe it
