---
icon: lucide/git-branch
---

# Versions

| Release | Status | Issue | Related |
| ------- | ------ | ----- | ------- |
| [v0.1.0](../changelog.md#v010) | Released | — | [User guide](../../user/shelves.md) |

## Why

Every change to the layout can be gone back on: versions are saved by hand and before every change that matters.

## What you see

The [user guide](../../user/shelves.md) describes it as its user meets it.

## Rules

- The saved versions, newest first, each with when it was saved, its name if it has one, and how many albums it places; the one that equals the current layout is marked
- **Save version**: the layout as it is now, optionally under a name
- **Put back**: makes a version the current layout. Only where albums stand changes; the layout as it was is saved first when it wasn't, so putting back can itself be undone. Albums or shelves of the version that no longer exist are left out, and the screen says how many — a new album or shelf never takes their place, since ids are not reused (see [Cabinets & shelves](cabinets-shelves.md))
- Versions are also saved automatically: when a workbook is loaded, when a proposal is accepted, and before a proposal is accepted, a reorganisation starts, a move on the Move screen, placing several albums at once, making room on a full shelf, or removing an album that left Discogs (if the layout had unsaved changes), and — at most once an hour — before the layout is changed by hand, so an editing session in Layout always starts from a version to go back to
