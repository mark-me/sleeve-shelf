---
icon: lucide/bug
---

# Known issues

Problems found and not fixed yet. **Decision** in the Issue column marks one that waits for the owner's choice. A choice made without asking stays here until the owner has looked at it. A fixed issue leaves this page.

## Command line

| Issue | Risk | Impact | More |
| ----- | ---- | ------ | ---- |
| The `load` command loads a workbook over a collection at once, saying only how many albums and shelves it holds, not which albums lost their place or were added, as the preview in the browser does | Low | The owner loads by the command line on the work laptop; albums can leave the shelves unnamed there. They stay in the collection, and the layout before is kept as a version | [#112](https://github.com/mark-me/sleeve-shelf/issues/112) |

## Discogs

| Issue | Risk | Impact | More |
| ----- | ---- | ------ | ---- |
| **Decision** · The app does not meet the Discogs API terms: there is no notice that it is not affiliated with Discogs, no "Data provided by Discogs." next to the data, visitors and the guide's screenshots show stored covers and pictures (restricted to personal use), and the cache and images are kept for good where the terms allow six hours. Should visitors see no stored Discogs images, or covers straight from Discogs? And should Discogs be asked about the six hours before the idea is shown to them? | Medium | Small for the owner's own use; stands in the way of letting visitors in and of showing the idea to Discogs | [#101](https://github.com/mark-me/sleeve-shelf/issues/101) |

## Sorting and moving

| Issue | Risk | Impact | More |
| ----- | ---- | ------ | ---- |
| **Decision** · The order a proposal gives: most of the moving a proposal asks for comes from the order of the albums, not from where the shelves are cut. Only 666 of 1,108 albums stand in the order a proposal gives. Should a proposal keep closer to how the shelves stand now, sorting less strictly in return? To decide once the shelves are measured and the proposal can be measured again | Medium | How many records a reorganisation takes out | [#86](https://github.com/mark-me/sleeve-shelf/issues/86) |
| The families suggested from Discogs have not been checked against the real collection; that waits for the artist records to be fetched again | Low | A family may be suggested wrongly or missed; nothing changes until the owner accepts a suggestion | [#85](https://github.com/mark-me/sleeve-shelf/issues/85) |
