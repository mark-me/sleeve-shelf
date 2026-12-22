---
icon: lucide/circle-arrow-up
---

# Upgrading without losing anything

| Release | Status | Issue | Related |
| ------- | ------ | ----- | ------- |
| [v1.0.0](../roadmap.md#v100) | Planned | [#96](https://github.com/mark-me/sleeve-shelf/issues/96) | [Backup and updating](../../user/backup.md), [Data model](../../developer/data-model.md), [D5](../decisions.md#d5) |

## Why

The collection, its layout and its versions are years of the owner's work, kept in plain files in the data directory. Every release so far has read the files of the one before, but nothing checks it: a field renamed or a file left out would show only after an update, on the real collection.

## What you see

Nothing, as long as it works: after updating the app, the collection, the layout, its saved versions, a waiting proposal and the owner's own pictures and covers are all there, and every screen opens.

## Rules

- For every release from v0.11.0 on, the repository keeps a data directory made by that release's own code: a small collection loaded from a workbook, with cabinets and shelves, families, clusters, location rules, a saved version and a waiting proposal.
- A test opens each of them with the code as it is now, and checks that every screen opens and that what was there is still there: the albums, where they stand, the versions, the proposal.
- A change that breaks it is either fixed, or says in the changelog what the owner has to do when updating.
- The data holds nothing of the owner's own collection: it is made from a small workbook of its own.

## Not included

- The Discogs cache and stored images: they can be fetched again.
- Going back to an older release with data a newer one wrote.

## Open questions

- Whether v0.11.0 is the right first release, or an earlier one.
- Whether the data is made by running the release's code (from its tag) or kept by hand.

## Done when

- [ ] A script makes the data directory of a release from its tag
- [ ] The data of every release from v0.11.0 on is in the repository
- [ ] A test opens each with the current code and checks the screens and what they hold
- [ ] The developer guide says how to add the data of a new release
