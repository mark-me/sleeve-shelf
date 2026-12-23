---
icon: lucide/circle-arrow-up
---

# Upgrading without losing anything

| Release | Status | Issue | Related |
| ------- | ------ | ----- | ------- |
| [v1.0.0](../roadmap.md#v100) | Done | [#96](https://github.com/mark-me/sleeve-shelf/issues/96) | [Backup and updating](../../user/backup.md), [Data model](../../developer/data-model.md), [D5](../decisions.md#d5) |

## Why

The collection, its layout and its versions are years of the owner's work, kept in plain files in the data directory. Every release so far has read the files of the one before, but nothing checked it: a field renamed or a file left out would have shown only after an update, on the real collection.

## What you see

Nothing, as long as it works: after updating the app, the collection, the layout, its saved versions, a waiting proposal and the owner's own pictures and covers are all there, and every screen opens.

## Rules

- For every release from v0.11.0 on, the repository keeps a data directory made by that release's own code: a small collection loaded from a workbook, with cabinets and shelves, families, clusters, location rules, saved versions, a waiting proposal, a reorganisation under way, and a picture and a cover of the owner's own.
- A script makes it, from the release's tag: it uses that release as its owner does, through its screens, and writes down what the release says is in it.
- A test opens each of them with the code as it is now, and checks that every screen opens and that what was there is still there: the albums, where they stand, the versions, the proposal, the settings and the owner's password. It also checks that nothing is lost once the files are written again, and that the owner can go on: with the reorganisation, with putting a version back, and with accepting the proposal.
- A change that breaks it is either fixed, or says in the changelog what the owner has to do when updating.
- A release is not prepared without its data: the check of the documentation fails when the newest release in the changelog has none.
- The data holds nothing of the owner's own collection: every name in it is made up.

## Not included

- The Discogs cache and stored images: they can be fetched again.
- The Discogs token and the key that signs a login: a secret has no place in a repository, not even a made-up one.
- Data of releases before v0.11.0.
- Going back to an older release with data a newer one wrote.

## Done when

- [x] A script makes the data directory of a release from its tag
- [x] The data of every release from v0.11.0 on is in the repository
- [x] A test opens each with the current code and checks the screens and what they hold
- [x] The developer guide says how to add the data of a new release
