---
icon: lucide/book-check
---

# The guides describe what the app does

| Release | Status | Issue | Related |
| ------- | ------ | ----- | ------- |
| [v1.0.0](../roadmap.md#v100) | Done | [#97](https://github.com/mark-me/sleeve-shelf/issues/97) | [User guide](../../user/index.md), [Functional design](index.md) |

## Why

The user guide is also the app's help. A promise in it that the app doesn't keep sends the owner or a visitor looking for something that isn't there; something the app does that the guide doesn't say stays unknown.

## What you see

The user guide and the help say what the app does, and nothing it doesn't, with screenshots of the screens as they are.

## Rules

- Every claim in the user guide is checked against the app: by a test where one covers it, otherwise by trying it.
- What the app does differently is either put right in the guide, or, when the app is wrong, recorded as a known issue with its issue.
- The feature pages under Functional design are checked the same way, page by page, as they hold the rules the app follows ([#163](https://github.com/mark-me/sleeve-shelf/issues/163)). What they measured on the owner's collection stays as it was measured at the time.
- The screenshots are taken again.

## Not included

- Rewriting the guides: only what is wrong or missing changes.
- The developer guide, which the tests already keep close to the code (`tests/test_docs.py`).

## Done when

- [x] Every page of the user guide is checked against the app
- [x] What differs is put right, or on known issues with its issue
- [x] The screenshots are taken again
- [x] Every feature page is checked against the app
