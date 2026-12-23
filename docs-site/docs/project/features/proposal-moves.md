---
icon: lucide/list-tree
---

# What moves in a proposal

| Release | Status | Issue | Related |
| ------- | ------ | ----- | ------- |
| [v0.13.0](../roadmap.md#v0130) | Planned | [#141](https://github.com/mark-me/sleeve-shelf/issues/141) | [The sorting proposal](proposal.md), [A strict or a calm proposal](strict-or-calm.md) |

## Why

The Proposal screen says how many albums move, and per shelf how many stand there now and in the proposal. It does not say which. A shelf that goes from 60 to 60 albums may keep all of them or none, so the figures say little about what the proposal does.

## What you see

Under *What changes per shelf*, each shelf opens to a list of the albums that come to it and those that leave it, each with the shelf it comes from or goes to. Where albums do not fit, the screen says how many centimetres of shelf there is too little.

## Rules

- An album that moves stands in two lists: leaving one shelf, coming to another.
- Each shelf says how many albums stay, come and leave, without opening it.
- An album without a place now is named as such where it comes in; one that does not fit is named as such where it leaves.
- An album that stays on its shelf but stands elsewhere on it is counted as staying, as the figures on the screen do now.
- The lists follow the proposal as it is, also after it was adjusted by hand.
- The centimetres short are the widths of the albums that do not fit, added up. When a width in that is an estimate, the figure is marked as one.
- Albums that do not fit because a location rule binds them to a full cabinet are counted apart, with the name of the cabinet: more shelves elsewhere would not help them.

## Not included

- Marking the moves on Layout or in Browse.
- Saying why an album stands where the proposal puts it.

## Open questions

None left: counting the albums a location rule keeps out apart was decided by Mark on 2026-12-23.

## Done when

- [ ] Each shelf of a proposal lists the albums that come, with where from, and that leave, with where to
- [ ] The screen says how many centimetres are short when albums do not fit
- [ ] Tests cover albums without a place, albums that do not fit, and a proposal adjusted by hand
- [ ] The user guide and the changelog describe it
