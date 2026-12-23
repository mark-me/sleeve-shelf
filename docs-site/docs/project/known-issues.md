---
icon: lucide/bug
---

# Known issues

Problems found and not fixed yet. **Decision** in the Issue column marks one that waits for the owner's choice. A choice made without asking stays here until the owner has looked at it. A fixed issue leaves this page.

## Texts in the app

| Issue | Risk | Impact | More |
| ----- | ---- | ------ | ---- |
| Five texts say something else than the app does: on Rules (a rule does not keep other albums out of its cabinet, [D8](decisions.md#d8)), Discogs sync (a workbook does add albums to a collection), Settings (a bundle counts as vinyl in a sync too), Versions (more moments save a version) and Proposal (artists and albums keep the order they stand in) | Low | Someone may bind albums to a cabinet expecting it to be kept free; the others only mislead | [#153](https://github.com/mark-me/sleeve-shelf/issues/153) |

## Albums and artists

| Issue | Risk | Impact | More |
| ----- | ---- | ------ | ---- |
| An album's original year can only be confirmed by the workbook, not filled in or corrected in the app. An album's Manage tab gets a field for it | Low | With a wrong year at Discogs, or none, a new album gets the wrong place among the artist's albums, and an artist without a start year may get the wrong era band | [#154](https://github.com/mark-me/sleeve-shelf/issues/154) |
| Artists are shown with the number Discogs puts behind a name it has more than once, such as *Morphine (2)*; the lists of musicians leave it out | Low | Cosmetic: it looks like a count | [#155](https://github.com/mark-me/sleeve-shelf/issues/155) |

## Discogs

| Issue | Risk | Impact | More |
| ----- | ---- | ------ | ---- |
| **Decision** · Images and stored data do not meet the Discogs API terms: visitors and the guide's screenshots show stored covers and pictures (restricted to personal use), and the cache and images are kept for good where the terms allow six hours. Should visitors see no stored Discogs images, or covers straight from Discogs? And should Discogs be asked about the six hours before the idea is shown to them? | Medium | Small for the owner's own use; stands in the way of letting visitors in and of showing the idea to Discogs | [#101](https://github.com/mark-me/sleeve-shelf/issues/101) |
