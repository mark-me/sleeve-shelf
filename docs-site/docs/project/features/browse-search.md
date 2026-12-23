---
icon: lucide/search
---

# Browse and search

| Release | Status | Issue | Related |
| ------- | ------ | ----- | ------- |
| [v0.1.0](../changelog.md#v010) | Released | — | [User guide](../../user/browsing.md) |

## Why

Browsing is done standing at the cabinet, phone in hand: the app follows the shelves as they stand, so flipping through it is flipping through the real shelves.

## What you see

The [user guide](../../user/browsing.md) describes it as its user meets it.

## Rules

- **List or grid**: a shelf and search results can be shown as a list or as a wall of covers, with a switch in the bar above them, remembered per device. In the grid each album is its cover with its artist and title under it, the play button on the cover, and everything works as in a row: the cover and title open the album, the artist the artist. The list stays the default
- **Walking through**: besides the buttons, the arrow keys and a swipe go to the previous or next shelf; a swipe from the very edge of the screen is left to the phone. The bar says which shelf of how many this is
- **Search from every page**: a search field in the menu, on a phone in the bar at the top in place of the app's name, leads to the results here. Enter searches; only the field on this screen follows the typing, and it is the only field here — on Home too. Visitors have it too. The wizard and the login have none
- **A row opens the album**, on a shelf and among search results; its artist still opens the artist, its place the shelf with the album marked, and its play button plays
- **Playing an album**: every album, on a shelf and among search results, has a play button that plays its previews from Deezer one track after another, 30 seconds each; the track playing is shown under the album's title, and pressing again stops. One album plays at a time: pressing another stops the first, also while the first is still being looked up. An album Deezer does not have says so, pointing to its page, where Discogs' videos may be. Browse asks only Deezer, not Discogs, so a shelf stays quick. Finding the album and keeping it found works as on the album's page (see [Detail](album-page.md), *Listen*)
- **Searching while typing**: the results follow the search field a quarter of a second after the last keystroke, here and on the Artists screen, without leaving the field; emptying it goes back to browsing. Enter still works, also without JavaScript
- Crate-digging mode: renders the collection in physical order (cabinet → shelf → position within shelf), based on the current `Placement` data — scrolling through it mirrors flipping through the real shelves
- One shelf at a time, with previous/next shelf and a shelf picker to jump straight to any shelf. Within a shelf the albums are grouped under a heading per cluster and era band (the artist's cluster) in the cluster's colour (see [Colour in the app](app-colours.md)), each row showing artist, title, and original year
- Search bar filtering by artist, album title or song. Every word typed must occur in the artist or title, or in the artist, title and one song together: such a result names the songs that matched, up to three and how many more, under its title. An album found by its artist and title alone names no song; case and accents are ignored. The place on a result leads to its shelf with the album marked, or to the Unplaced albums list when it has none. The artist name on a shelf row opens that artist (see [Artists](artists.md))
- Each row shows the album's cover as a small square, on a shelf and in search results. An album without a cover keeps the space so the rows line up; while no album in the list has a cover (before the first sync) no space is kept at all
- **Mobile is the priority form factor for this screen** in particular — realistically used standing in front of the shelves: single-column layout, touch targets sized for tapping (prev/next shelf, search field), and the search bar / breadcrumb stay reachable without scrolling back up (e.g. sticky positioning)

### Settled along the way

- The tracklist comes with the release lookup the fetch run already makes for its styles, so a sync's new albums bring theirs without extra requests. A release fetched before tracklists were kept is asked for once more, for its tracklist alone: its styles and year stay as they were, so nothing in the sorting moves because of it. A search result found by a song names the song; the album's page shows its tracklist (see [An album's page](album-page.md))
- **The grid**: only on a shelf and among search results, not on Unplaced albums or an artist's page; in search results a song that matched and the place stay under the album; the size of a cover follows the width of the screen, at least 150 px, so two across on a phone. An album without a cover stays a grey square
- **Song search**: every word of the search has to be in the artist, title and one song together — words spread over two songs do not count; a result names at most three songs and how many more; an album found by its artist and title names no song, even when one would match too; the tracklist on an album's page is shown to visitors as well
