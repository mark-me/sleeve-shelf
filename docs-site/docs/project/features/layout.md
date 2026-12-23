---
icon: lucide/layout-grid
---

# Layout

| Release | Status | Issue | Related |
| ------- | ------ | ----- | ------- |
| [v0.1.0](../changelog.md#v010) | Released | — | [User guide](../../user/shelves.md) |

## Why

Layout is where the shelves are adjusted by hand, as the records really stand, or in a proposal before it is carried out.

## What you see

The [user guide](../../user/shelves.md) describes it as its user meets it.

## Rules

- All cabinets underneath one another, in the order set under [Cabinets & shelves](cabinets-shelves.md), each showing its shelves. A shelf has a bar for the occupied width, with the number of albums and the filled and total width; a shelf filled beyond its width is marked in red when the width was measured, and only greyed when it is an estimate (shown as ≈)
- The contents of a shelf are **blocks**: neighbouring albums of one artist form one block, showing the artist and the number of albums (a single album shows its title). A block shows the cover of its first album; split into single albums, each shows its own
- **Explanation folded away**: the screen opens with one line on what to do; how blocks, numbers and the ⋮ list work is behind "How does this work?". The notice above the shelves says in one line that every move is saved at once and a version from before is kept, with a link to Versions
- **Go to cabinet**: a list at the top of the screen, which stays there while scrolling, jumps to any cabinet — in another room through that room's tab — or to the albums not on a shelf
- **Dragging on a phone**: on a touch screen a block is held a moment (0.3 s) until it lifts before it can be dragged; a swipe that starts on a block scrolls the page instead. A mouse drags at once
- **Drag and drop** (SortableJS) moves a block between or within shelves; every move is saved at once and the bars update. Clicking the number on a block splits it into single albums, so one album can be moved on its own. While dragging, the page scrolls along as soon as the pointer comes within some 160 px of the top or bottom of the window, so a block can be carried from the tray to a shelf far up the page
- **The level to drag at**: a switch at the top, albums or artists; in the proposal also families and clusters, and what stands behind a dropped block moves on along the shelves of all cabinets there (see [Dragging families and clusters](drag-families-clusters.md))
- **Undo**: after a move a bar offers **Undo**, which puts the shelves that move touched back as they were and loads the page anew. Only the last move, on this page; the versions remain the way further back. A block sent to a shelf in another room goes to that room's tab, where no bar is offered
- **To a shelf far away, without dragging**: every block has a ⋮ button — a right-click on the block does the same — that opens a list of all shelves, per cabinet and across all rooms, each with how full it is; the shelf the block stands on is marked. Picking a shelf puts the block at the end of it, saved at once like a drag, and the page jumps to the block there and marks it for a moment, so its exact spot can be set by dragging within the shelf. A shelf in another room opens that room's tab, at the block. The list also offers taking the block off its shelf. A block split into single albums gives each album the button. Dragging stays as it is: this is an addition, for moves the scrolling makes awkward. **More ways to move…** (see [Move](move.md)) stands at the top of the list and opens the Move screen with the block chosen — the artist, or the album when the block is one album — in the shelves or the proposal, as Layout is
- **Not on a shelf**: a tray at the bottom holds the LPs without a place. Dragging from it places an album; dropping an album on it takes the album off its shelf
- **Which layout**: the screen adjusts the shelves as they are, or — when there is a proposal — the proposal, with a switch between the two. Adjusting the proposal changes nothing on the shelves until it is accepted; moved albums are marked as placed by hand
- A move that would lose or duplicate an album (the page being out of date, for instance) is refused and the screen asks to reload
- **One tab per room**: cabinets are grouped by the room set for them under Cabinets & shelves, one tab per room in the order the rooms first occur; cabinets without a room share a tab. With a single room there are no tabs. The tray of unplaced LPs is shown in every room
- The artist's name on a block opens that artist (see [Artists](artists.md))

### All cabinets at a glance

  - **All cabinets at a glance**: on top of Layout, folded away on a phone, every cabinet with its shelves as strips, each cabinet to its own scale — the light bar the shelf's width, on it the albums as runs of one colour per cluster (the colours of Connections), with the cluster's name in the run where it fits, a shelf over a measured width marked red and over an estimate grey; a cabinet's name leads to it. There is no legend (37 colours in one legend cannot be read): a tap on a colour shows that cluster on every shelf, the rest faded, and says its name, its albums and on how many shelves; a second tap shows all again. Clusters are told apart by their id, not their name, as two may share one. It shows the shelves or the proposal, as Layout does, and is fetched anew after every move, so the whole stays in view while working; only the latest answer is shown when moves follow each other quickly, and an overview that cannot be fetched is tried once more and then marked as out of date, faded, with the advice to reload

### Settled along the way

- **Calmer screens**: on Layout the notice that every move is saved is put away per device with **Got it**, and comes back with cleared browser data; the reachability on a shelf is no longer in the accent colour; in the lists of albums to place an estimated width that is exceeded is said once below the list, while a measured width stays on the row in the warning colour and the album's own page keeps saying it in full
- **Visually, seeing the whole** (replacing the two steps that were to follow: the Move screen still felt opaque, as its result is a table): Layout gets *all cabinets at a glance*, and levels to drag at — albums, artists, families, clusters — so a whole family or cluster is dragged like an artist now, and what stands behind moves on along the shelves of **all cabinets**, by width. Families and clusters are dragged **in the proposal only**: on the real shelves dragging a cluster means moving hundreds of records, which is what a proposal and Reorganise are for; on the shelves Layout stays at albums and artists. After dragging a cluster, the order of the clusters can be made so for good. The Move screen stays for what is better found than dragged: searching, next to an album, where it belongs
