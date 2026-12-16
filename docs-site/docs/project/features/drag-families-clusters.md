# Dragging families and clusters

| Release | Status | Issue | Related |
| ------- | ------ | ----- | ------- |
| [v0.12.0](../roadmap.md#v0120) | Planned | [#83](https://github.com/mark-me/sleeve-shelf/issues/83) | [Dragging in Layout](../../user/shelves.md#dragging-in-layout), [The sorting proposal](../../user/proposal.md#the-sorting-proposal), [D4](../decisions.md#d4) |

## 🤔 Why

Moving a family or a cluster in a proposal now means the Move screen: choosing what, then where, then reading the result as a table. That felt opaque. On Layout you see the shelves, but you can only drag an album or an artist. Dragging a whole family or cluster, with all cabinets at a glance above it, shows what happens while you do it.

## 👀 What you see

Layout gets levels to drag at: albums, artists, families and clusters. At the family or cluster level a block holds the whole family or cluster, and you drag it like an artist now. What stands behind it moves on along the shelves, through all cabinets, by width. All cabinets at a glance follows every move. After dragging a cluster, you can make the new order of the clusters the order for good.

## ⚖️ Rules

- Families and clusters are dragged **in the proposal only**. On the shelves Layout stays at albums and artists: dragging a cluster there would mean moving hundreds of records by hand, which is what a proposal and Reorganise are for ([D4](../decisions.md#d4)).
- What stands behind the dragged block moves on along the shelves of all cabinets, by width, not only on the shelf it was dropped on.
- Making the order of the clusters so for good is a choice after the drag, never done by itself.
- The Move screen stays for what is better found than dragged: searching, next to an album, where it belongs.

## ⛔ Not included

- Dragging families and clusters on the shelves themselves.
- Changing a location rule by dragging.

## ❔ Open questions

- How the level is chosen: a switch above Layout, or the block's own menu.
- Whether what stands behind also moves on through all cabinets when an album or an artist is dragged in the proposal, or only for a family or cluster.
- What happens to what runs off the end of the last shelf: left without a place, as a proposal does with what doesn't fit.
- A family or cluster bound to a cabinet by a location rule: whether it can be dragged out of that cabinet, and what happens to the rule.
- Whether a drag of a family or cluster can be undone with **Undo**, as a drag of an album or artist can.

## 🏁 Done when

- [ ] In the proposal, Layout offers the levels album, artist, family and cluster; on the shelves only album and artist
- [ ] A family or cluster dragged in the proposal moves whole, and what stands behind moves on through all cabinets by width
- [ ] After dragging a cluster, the order of the clusters can be made so for good
- [ ] All cabinets at a glance shows the proposal after every drag
- [ ] It works on a phone, holding a block before dragging it
- [ ] The user guide describes it, with its Dutch in the translations
