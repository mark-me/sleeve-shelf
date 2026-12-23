---
icon: lucide/cog
---

# Sorting engine

The sorting engine in `sorting/` is a set of pure functions on domain objects: no storage, no web. The application services load what it needs, call it, and save the result. That keeps every step testable on its own, with lists of dataclasses.

## 🏗️ From collection to proposal

```mermaid
flowchart LR
    A[Albums, artists,<br/>assignments, families] --> B[build_units<br/><small>order.py</small>]
    B --> C[order_albums<br/><small>order.py</small>]
    C --> D[place<br/><small>placement.py</small>]
    S[Shelves in walking order<br/>+ location rules] --> D
    D --> E[ProposedPlacement]
    D --> F[Albums left out]
```

1. **`build_units`** turns artists into *units*: an artist on its own, or a family taken as one. Each unit gets a cluster (confirmed, or proposed — see below), an era band from its start year (`eras.band_of`), and a sort name.
2. **`order_albums`** puts every album in its place in one long row: by the clusters' order and era band; within a band the units, and within a unit the albums, keep the order they stand in now (`standing`, each album's place along the walked shelves, from `proposal._standing`). Only what stands nowhere yet goes by unit name, or by original year and title, before the first standing one the rule puts after it (`_keep_order`). `sort_collection(store, unplaced)` treats albums being moved as standing nowhere.
3. **`place`** fills the shelves with that row, in walking order. What fits is what filling every shelf would place, with some room left on each, but the boundaries between the shelves are chosen so that as many albums as possible stay on the shelf they stand on (`fill_shelves_keeping`); a shelf once passed is not gone back to. Location rules restrict albums to a cabinet without reserving it ([D8](../project/decisions.md#d8)): with rules, the row is filled cabinet by cabinet, each taking its bound albums and as many of the others, from the front of the row, as still fit next to them, all in the row's order. Without rules the row runs over all shelves at once. What doesn't fit is returned, not forced in. A calm proposal uses `place_in_own_cabinet` instead: each album goes in its own cabinet (`own_cabinets`: where it stands, or for one that stands nowhere where most of its artist or family, its era or its cluster stands), and only what does not fit there goes to the first cabinet with room. Within a cabinet the row and `fill_shelves_keeping` work the same.

`shelving/proposal.py` runs these steps and saves the result as a `ProposedPlacement`; `library/taking_part.py` decides which albums take part (LPs, and whatever already stands on a shelf) and which shelves are filled (not a showcase, not a cabinet kept outside the sorting, not a shelf without a width).

## 🧲 Clusters from styles and connections

An artist without a confirmed cluster gets a proposed one:

- **`sorting/connections.py`** looks at whom Discogs directly connects the artist to — its other names, a band of its own — and proposes their confirmed cluster. Loose connections (a band several artists share, a sideman's bands, a band called after another leader) only indicate; they don't decide.
- Without a close connection, **`order.propose_cluster`** takes the cluster most of the artist's albums' styles point to; on a tie, the cluster of its earliest album.

A style is mapped to the cluster most of the artists carrying it were curated into.

## 🤝 Families

**`sorting/families.py`** suggests families in two ways. From the names, an artist whose name appears inside others' names gathers them; a name naming several goes to the place — a family, or an artist with every name that leads to it — with the most albums, on a tie the one named first, and keeps the others in `FamilySuggestion.others`. A name already in a family is suggested to move (an addition to the other family) when a family it names has more albums. `alias_groups.join` puts a joint billing with another artist it names. From Discogs membership, an artist is joined with its other names and with the bands it is in — but nothing is chained through fellow members, a band shared by two artists in the collection belongs to neither, and a person in more of the collection's bands than the setting `sideman_bands` (default 4) counts as a sideman. A band called after its leader (`is_led_by_another`: a trio, a quintet, "And His Orchestra") is joined only with an artist whose name is in it. Both modules take the limit as `max_bands`; `alias_groups.py` reads it from the settings. An existing family is only ever extended.

## 🎯 A spot for a new purchase

**`sorting/spots.py`** finds a spot for an album that stands on no shelf, in the layout *as it stands* rather than in a fresh sorting: next to the artist's other albums, else among the artists of the same era band in its cluster, else in its cluster, else where its cluster comes in the order. Only the cabinet holding most of those albums counts, so a few albums kept elsewhere are no place to add to. Room on the shelf is reported, not enforced.

**`sorting/making_room.py`** finds the fewest albums to pass on when that shelf is full. `make_room` tries every number of albums to send to the shelf before it, with the fewest to the shelf after it that then suffice, and follows each side until a shelf has room. It returns `Push`es, the furthest first, so that every shelf has room when its turn comes. `shelving/making_room.py` works out the row of shelves and carries the plan out.

## 🪑 From proposal to steps

**`sorting/reorganising.py`** works out how to get from the shelves as they stand to a new layout, without more records out of the cabinets than fit on the table. `plan` takes a `Situation` (the shelves, the target, what lies on the table and what is set aside) and returns rounds of `Step`s, each round ending with an empty table. Albums that already stand on their shelf in the right order stay. `carry_out` does one step. Nothing of the plan is kept: `shelving/reorganising.py` works it out anew for every page, so a change by hand meanwhile is simply part of the situation.
