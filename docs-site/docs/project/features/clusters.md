---
icon: lucide/shapes
---

# Clusters

| Release | Status | Issue | Related |
| ------- | ------ | ----- | ------- |
| [v0.1.0](../changelog.md#v010) | Released | — | [User guide](../../user/sorting.md) |

## Why

Clusters are the owner's groups of artists that belong together by sound, in the order they follow each other across the shelves.

## What you see

The [user guide](../../user/sorting.md) describes it as its user meets it.

## Rules

- A list of all clusters **in their order across the shelves**, each with its number of artists (linking to those artists) and albums, and the Discogs styles that point at it. On a phone the list shows name, artists and the arrows; albums, styles and merging are on wider screens. Up/down arrows change the order (see [the sorting](sorting.md#clusters))
- **Merging**: tick two or more clusters and merge them. Their artists, styles, and location rules move into the cluster with the most albums, which keeps its place in the order — and its name, unless another is given. This doesn't go through the confirmation flow ([the sorting](sorting.md#confirmation)), since merging is itself the user's confirmed action
- **One cluster**: rename it, and see the styles pointing at it — each can be pointed at another cluster, which changes what is proposed for new artists carrying that style. A cluster without artists, styles, and rules can be removed
- **Moving an artist to another cluster** is done on the artist (see [Artists](artists.md)), where a new cluster can also be made
- Purely a taxonomy action — it does not itself move any physical Placement. Generating a sorting proposal is what applies the new grouping and order to the layout. A cluster's page has a **Move…** button to the Move screen, with the cluster chosen
