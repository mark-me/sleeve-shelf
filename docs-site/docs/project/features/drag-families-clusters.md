---
icon: lucide/move
---

# Dragging families and clusters

| Release | Status | Issue | Related |
| ------- | ------ | ----- | ------- |
| [v0.12.0](../roadmap.md#v0120) | Done | [#83](https://github.com/mark-me/sleeve-shelf/issues/83) | [Dragging in Layout](../../user/shelves.md#dragging-in-layout), [Dragging in the proposal](../../user/proposal.md#dragging-in-the-proposal), [D4](../decisions.md#d4) |

## Why

Moving a family or a cluster in a proposal now means the Move screen: choosing what, then where, then reading the result as a table. That felt opaque. On Layout you see the shelves, but you can only drag an album or an artist. Dragging a whole family or cluster, with all cabinets at a glance above it, shows what happens while you do it.

## What you see

A switch above Layout sets the level to drag at: albums, artists, families or clusters. On the shelves it offers albums and artists; in the proposal all four. At the family or cluster level a block holds the whole family or cluster, and you drag it like an artist now. In the proposal, what stands behind moves on along the shelves, through all cabinets, by width. All cabinets at a glance follows every move. After dragging a cluster, you can make the new order of the clusters the order for good.

## Rules

- Families and clusters are dragged **in the proposal only**. On the shelves Layout stays at albums and artists: dragging a cluster there would mean moving hundreds of records by hand, which is what a proposal and Reorganise are for ([D4](../decisions.md#d4)).
- **In the proposal, a drag works the same at every level**: what stands behind the dropped block moves on along the shelves of all cabinets, by width, not only on the shelf it was dropped on. On the shelves dragging stays as it is.
- **What runs off the last shelf** is left without a place, as a proposal does with what doesn't fit. Layout says how many albums that is.
- **A location rule**: a family or cluster bound to a cabinet can be dragged to another cabinet. Layout then asks whether the rule moves to the new cabinet. If it doesn't, the next proposal puts it back in its own cabinet.
- **Undo** after every drag puts everything back: the block, what moved on behind it, and a rule that moved along.
- Making the order of the clusters so for good is a choice after the drag, never done by itself.
- The Move screen stays for what is better found than dragged: searching, next to an album, where it belongs.
- **Moving on keeps as much as it can**: the row is filled out as a proposal fills it, with the room the settings leave on each shelf, and with as many albums as possible staying on their shelf. A showcase and a cabinet kept outside the sorting take a block just where it is dropped, without anything moving on.
- **A rule that moves along** binds the family or cluster to the new cabinet without reserving it ([D8](../decisions.md#d8)): what stood there stays, as far as there is room next to it.
- **On no shelf** the albums stay in blocks per artist at the family and cluster levels: they are not a run of anything yet.

## Not included

- Dragging families and clusters on the shelves themselves.
- Moving a location rule other than for a family or cluster dragged out of its cabinet.

## Open questions

None left: the level switch, moving on at every level, what runs off the last shelf, location rules and Undo were decided by Mark on 2026-12-16.

## Done when

- [x] A switch above Layout sets the level: album and artist on the shelves; album, artist, family and cluster in the proposal
- [x] A family or cluster dragged in the proposal moves whole
- [x] In the proposal, what stands behind moves on through all cabinets by width, at every level; what runs off the last shelf is left without a place, and Layout says how many
- [x] Dragging a family or cluster out of the cabinet its rule binds it to asks whether the rule moves along
- [x] Undo puts back the block, what moved on and a rule that moved along
- [x] After dragging a cluster, the order of the clusters can be made so for good
- [x] All cabinets at a glance shows the proposal after every drag
- [x] It works on a phone, holding a block before dragging it
- [x] The user guide describes it, with its Dutch in the translations
