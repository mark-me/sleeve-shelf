# Known issues

Problems found and not fixed yet. **Decision** in the Issue column marks one that waits for the owner's choice. A choice made without asking stays here until the owner has looked at it. A fixed issue leaves this page.

## Screens

| Issue | Risk | Impact | More |
| ----- | ---- | ------ | ---- |
| Before there is a collection, the welcome, upload and preview pages hide the whole menu: no link to the help and no choice of language; on a phone the menu button opens nothing | Low | A first-time user is left without help and perhaps in the wrong language; the owner meets it only once | [#102](https://github.com/mark-me/sleeve-shelf/issues/102) |
| With a collection loaded, the workbook's preview says only in general that albums it does not list become unplaced and new ones are added, not how many or which | Low | Loading a workbook can take many albums off the shelves without the number shown first; they stay in the collection, and the layout before loading is kept as a version | [#104](https://github.com/mark-me/sleeve-shelf/issues/104) |

## Command line

| Issue | Risk | Impact | More |
| ----- | ---- | ------ | ---- |
| When `load` or `import-discogs` cannot read its file (a sheet or column missing, or no such file), it shows a Python traceback with the message only on its last line | Low | The reason is hard to find; nothing is loaded. The command line is the way around uploads on the work laptop | [#105](https://github.com/mark-me/sleeve-shelf/issues/105) |

## Discogs

| Issue | Risk | Impact | More |
| ----- | ---- | ------ | ---- |
| **Decision** · The app does not meet the Discogs API terms: there is no notice that it is not affiliated with Discogs, no "Data provided by Discogs." next to the data, visitors and the guide's screenshots show stored covers and pictures (restricted to personal use), and the cache and images are kept for good where the terms allow six hours. Should visitors see no stored Discogs images, or covers straight from Discogs? And should Discogs be asked about the six hours before the idea is shown to them? | Medium | Small for the owner's own use; stands in the way of letting visitors in and of showing the idea to Discogs | [#101](https://github.com/mark-me/sleeve-shelf/issues/101) |

## Sorting and moving

| Issue | Risk | Impact | More |
| ----- | ---- | ------ | ---- |
| **Decision** · The order a proposal gives: most of the moving a proposal asks for comes from the order of the albums, not from where the shelves are cut. Only 666 of 1,108 albums stand in the order a proposal gives. Should a proposal keep closer to how the shelves stand now, sorting less strictly in return? To decide once the shelves are measured and the proposal can be measured again | Medium | How many records a reorganisation takes out | [#86](https://github.com/mark-me/sleeve-shelf/issues/86) |
| The families suggested from Discogs have not been checked against the real collection; that waits for the artist records to be fetched again | Low | A family may be suggested wrongly or missed; nothing changes until the owner accepts a suggestion | [#85](https://github.com/mark-me/sleeve-shelf/issues/85) |
