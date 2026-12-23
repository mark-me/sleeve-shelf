---
icon: lucide/wand-sparkles
---

# The sorting proposal

| Release | Status | Issue | Related |
| ------- | ------ | ----- | ------- |
| [v0.1.0](../changelog.md#v010) | Released | — | [User guide](../../user/proposal.md) |

## Why

A proposal shows what the shelves would look like sorted, next to the layout as it stands, so it can be looked at and adjusted before anything moves.

## What you see

The [user guide](../../user/proposal.md) describes it as its user meets it.

## Rules

- **Before generating**: how many albums are to be placed (those standing in a showcase or in a cabinet kept outside the sorting are not counted), how many shelves will be filled, and which shelves are skipped and why. If suggested artist families have not been looked at yet, the screen says so and links to them — families decide which artists stand together
- **Strict or calm** is chosen each time a proposal is made (see [A strict or a calm proposal](strict-or-calm.md))
- **Generate a proposal** sorts the collection and fills the shelves (see [the sorting](sorting.md)); it takes well under a second
- **Three steps, in the order they are gone through**, so that the new layout is looked at before anything is carried out: **1 · Look at it** — the counters, *Browse the proposal* as the first button, and links down to what changes per shelf and what does not fit; **2 · Adjust it, if you like** — Layout or the Move screen switched to the proposal, *Generate again* (saying that it starts from the shelves as they are, so changes by hand to the proposal are lost) and *Discard*; **3 · Carry it out** — *Reorganise* and *Accept at once*. The Reorganise screen does not start a proposal itself: while one waits it leads to the proposal, and Layout's notice on the proposal leads back to step 3
- **The proposal**: counters for albums placed, albums that go to another shelf, albums that stay on their shelf, albums that do not fit, and about how many rounds of a table full carrying it out takes. Per cabinet a table of its shelves with width, filled width now and proposed, and number of albums now and proposed, each shelf linking to its proposed contents, and opening to which albums come and leave (see [What moves in a proposal](proposal-moves.md))
- **Browse the proposal**: the proposal can be walked shelf by shelf exactly like the real shelves in Browse/Search, under a notice that it is the proposal; search stays on the current layout
- **Do not fit**: the albums no shelf had room for, marking those that stand on a shelf now, with how wide they are together; those a location rule binds to a full cabinet apart
- **Reorganise** and **Accept at once** (see [Reorganising](reorganising.md)), **Generate again** (after changing families, clusters, cabinets and shelves, or widths), and **Discard**
- Adjusting the proposal by hand — moving albums between and within shelves — is done on the Layout screen, switched to the proposal (see [Layout](layout.md)), where whole families and clusters can be dragged too (see [Dragging families and clusters](drag-families-clusters.md)), or on the [Move](move.md) screen
