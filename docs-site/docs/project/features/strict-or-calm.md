---
icon: lucide/scale-3d
---

# A strict or a calm proposal

| Release | Status | Issue | Related |
| ------- | ------ | ----- | ------- |
| [v0.13.0](../roadmap.md#v0130) | Planned | [#86](https://github.com/mark-me/sleeve-shelf/issues/86) | [The sorting proposal](proposal.md), [The sorting](sorting.md), [Reorganising](reorganising.md) |

## Why

Most of the moving a proposal asks for comes from the order of the albums, not from where the shelves are cut. The further the shelves stand from the order of the sorting, the more records have to come out. In the collection the app is tried on, 666 of 1,108 albums stand in the order a proposal gives, so some 440 have to move however the shelves are cut. How much moving a stricter order is worth differs per owner.

## What you see

When making a proposal you choose how closely it keeps to the shelves as they stand: **strict**, the full sorting as it is now, or **calm**, closer to how the shelves stand, with fewer records to move. The proposal says which of the two it is, and how many albums move.

## Rules

- **Strict** is what a proposal does now, and stays the choice made beforehand.
- **Calm** keeps the clusters and families together, and keeps to the location rules, as strict does.
- An album that stands nowhere yet gets its place by the same rules in both.
- Both keep as many albums as possible on their shelf when the shelves are cut.
- Shelves without any albums placed give the same proposal either way.

## Not included

- A scale with steps between the two.
- Two proposals next to each other: there is one at a time, as now.

## Open questions

- **What does calm let go of?** Recommended: the era bands. Within a cluster the artists and families then keep the order they stand in, instead of being put in order of era first. Letting go of the order of the clusters as well would save more moving, but that order is one the owner set.
- **Is the choice remembered?** Recommended: the last one chosen is offered the next time.
- [Reorganising](reorganising.md) says that the calmer proposal *is* the proposal, with no second one next to it. That was about where the shelves are cut, which stays so for both; the page has to say so once this is built.

## Done when

- [ ] What calm lets go of is decided
- [ ] A proposal can be made strict or calm, and says which it is
- [ ] On the example workbook, a calm proposal moves fewer albums than a strict one, and the difference is recorded
- [ ] Tests cover both, with clusters, families, location rules and albums that stand nowhere yet
- [ ] The user guide and the changelog describe it
