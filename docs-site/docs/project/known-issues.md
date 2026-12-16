# Known issues

Problems found and not fixed yet. **Decision** in the Issue column marks one that waits for the owner's choice. A choice made without asking stays here until the owner has looked at it. A fixed issue leaves this page.

## 🐞 Screens

| Issue | Risk | Impact | More |
| ----- | ---- | ------ | ---- |
| The upload and preview pages of the workbook have only been exercised by tests, never looked at | Low | Something on them may be unclear or wrong without anyone noticing. Only when loading a workbook through the browser; the `load` command is the way around it | [#81](https://github.com/mark-me/sleeve-shelf/issues/81) |
| **Decision** · All cabinets at a glance: the details were chosen without asking. It stands above the shelves on Layout, not on a screen of its own; open on a computer, folded on a phone; each cabinet to its own scale; a tap rather than hovering; a cabinet's name leads to it, a shelf's strip gives its figures on hover | Low | How the overview reads and where it stands | [#87](https://github.com/mark-me/sleeve-shelf/issues/87) |
| **Decision** · The proposal in three steps: the details were chosen without asking. Three numbered cards at the top, the table per shelf and the albums that don't fit below them rather than inside step 1; Reorganise without a running reorganisation only leads to the proposal | Low | How the proposal screen reads | [#88](https://github.com/mark-me/sleeve-shelf/issues/88) |
| **Decision** · Measure shelves: the details were chosen without asking. A page of its own under Cabinets; a measured shelf shows its width in the field, an estimate leaves it empty; a saved width stays measured, with no way back to an estimate on this page; a new proposal only on the button | Low | Measuring at the cabinet | [#89](https://github.com/mark-me/sleeve-shelf/issues/89) |

## 🔀 Sorting and moving

| Issue | Risk | Impact | More |
| ----- | ---- | ------ | ---- |
| **Decision** · The order a proposal gives: most of the moving a proposal asks for comes from the order of the albums, not from where the shelves are cut. Only 666 of 1,108 albums stand in the order a proposal gives. Should a proposal keep closer to how the shelves stand now, sorting less strictly in return? To decide once the shelves are measured and the proposal can be measured again | Medium | How many records a reorganisation takes out | [#86](https://github.com/mark-me/sleeve-shelf/issues/86) |
| **Decision** · Moving in the proposal: the details were chosen without asking. The switch between shelves and proposal and its names are as in Layout; the choice is carried in the address of every link and form | Low | Moving in a proposal | [#90](https://github.com/mark-me/sleeve-shelf/issues/90) |
| The families suggested from Discogs have not been checked against the real collection; that waits for the artist records to be fetched again | Low | A family may be suggested wrongly or missed; nothing changes until the owner accepts a suggestion | [#85](https://github.com/mark-me/sleeve-shelf/issues/85) |

## 🛰️ Discogs

| Issue | Risk | Impact | More |
| ----- | ---- | ------ | ---- |
| **Decision** · Musicians looked up: the details were chosen without asking. Musicians are kept in a file of their own, counted within the bar of the artists' pictures rather than as a step of their own, and no picture of them is fetched | Low | What the Discogs round shows, and musicians without a picture in Connections | [#91](https://github.com/mark-me/sleeve-shelf/issues/91) |
