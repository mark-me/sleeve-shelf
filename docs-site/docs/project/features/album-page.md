---
icon: lucide/disc-3
---

# An album's page

| Release | Status | Issue | Related |
| ------- | ------ | ----- | ------- |
| [v0.1.0](../changelog.md#v010) | Released | — | [User guide](../../user/albums-and-artists.md) |

## Why

An album's page says where the record stands, what is on it and how to listen to it, and is where the owner places or moves it.

## What you see

The [user guide](../../user/albums-and-artists.md) describes it as its user meets it.

## Rules

**The album** has a page of its own, reached from its title wherever an album is named: on a shelf and among search results in Browse/Search, in the Unplaced albums list, on its artist's page, the Dashboard, the Showcase, Layout (a single album, or one split from its block), Connections, Statistics, Album widths, the Discogs screen, a sorting proposal's albums that do not fit, and the Move screen. A search result leads by its title to the album, by its artist to the artist and by its place to the shelf with the album marked; a tie's album on Connections likewise. Only a neighbour named with a suggested spot still leads to the shelf, as it says where.

**Three tabs**: **Album** holds what the album is, **Statistics** what the collection says about it (both for visitors too), **Manage**, the owner's only, what can be changed. Three rather than the artist page's two, as editing, information and statistics are kept apart. Album holds the points below down to Listen; Manage the suggested spot with its button, the width, the original year, location rules and Move. While an LP stands on no shelf, Album tells the owner so with a link to Manage. A visitor, who cannot open Manage, reads the suggested spot on Album. Each tab fetches only what it shows.

**Statistics**: the number of songs and, when Discogs gives every length, the minutes, with how many are on other albums too; its place among the artist's albums by original year, with the album before and after it (not for a compilation's *Various*); **Who is on it**, those credited on the record as on the Connections screen but for the artist named on it — at most fifteen, those on the most albums of the collection first, counting an artist's own albums, each linking to the artist or a musician's connections; **With the same people**, at most five albums with two or more of them; **Who wrote the songs**, by number of songs; its styles and its label (of the owner's pressing, with its catalogue number) with the number of albums of the collection that have them, the label even when it is left out of the ties; and the other albums of its year, six and how many more. An album about which nothing is known says so.

**Along the shelves**: under where it stands, on every tab, the album before and after it in the order the shelves are walked, on over the next shelf at the end of one, staying on that tab; the arrow keys and a swipe go there too. An album on no shelf has none.

**The Album tab** shows:

- The cover, at the full size of the small image a sync stores (150 px square) — an album without a cover shows none. **Enlarging**: the cover is a button that opens the large image in a pop-up over the page, closed by the close button, by clicking the image or beside it, or with Escape. The large image is only fetched when the pop-up is opened, so the page stays as light as before, on a phone too; it fits the screen (at most 640 px wide). An album that has no large image yet (synced before this was built) is not enlargeable until the next sync
- The artist (linking back), and the original year with whether it was confirmed by hand
- **Where it stands comes first**: under the title on every tab, a button to its shelf with the album marked, or that it stands on no shelf; beside it the **play button** Browse has, which plays its previews one track after another. Only one thing plays at a time: it stops what plays under Listen, and the other way round
- The cluster and era band it is sorted under, its Discogs styles; its format and the link to the release on Discogs folded away under **More details** (the Discogs link also stands beside the title); a notice when the album is no longer in the Discogs collection, or when it is a single or EP kept outside the layout
- **Tracklist**: the songs with their position and duration, as Discogs lists them — headings such as "Side A" left out, a medley by its parts. Visitors see it too. While the release has not been fetched with its tracklist yet, the owner is told it comes with the next fetch
- **Listen**: loaded after the page is shown, so the page never waits for it. From **Deezer** (free, no key) the album found by artist and title, with its cover, title and a link to it, and per track a button that plays its 30-second preview, one at a time. The album found counts only when title and artist are both close to ours, and a live record, remix, soundtrack, tribute, karaoke, instrumental or cover version of the same name is never taken for it unless ours is one; on several the plain edition wins. With several artists credited, the first is searched for too. *Not this album* turns a wrong find down for good. Below that the **videos Discogs lists** for the album's release — mostly YouTube, often whole tracks — played only when asked for, through youtube-nocookie, so the page loads nothing from YouTube before that. As anyone can add a video to a release, only web addresses (http and https) are taken — a `javascript:` link would run a stranger's script within the app; one thing plays at a time, a video being taken away again when a preview or another video starts. An album Deezer does not have is looked for again after 30 days. Without a connection the block says listening needs one. Measured on 50 random LPs of the collection: Deezer had 37 (74%), every one the right album or an edition of it; the rest are mostly old compilations and less known pressings
- **The same songs elsewhere**: under the tracklist, each song that other albums of the collection have too — told apart by their writers as on the Connections screen — with those albums (any artist, the same one included), each linking to its page and saying where it stands; at most five per song and how many more. Visitors see it too; an album none of whose songs is elsewhere has no such part

**The Manage tab** also holds:

- **Width**: the estimate, and the measured width to set or clear — the same action as on the Album widths screen
- **Original year**: to fill in or correct, with the year Discogs gives beside it. A saved year, also the one already there, is confirmed, so a sync leaves it alone; emptied, the album has the year from Discogs again (that of the master, else of the pressing; unknown without either). Albums that stand keep their place: the year counts for where a new album goes, and for the era band of an artist without a start year at the next proposal
- **Cover**: a cover of one's own, for a release Discogs has none of or a sleeve that differs from it. It is shown everywhere instead of Discogs' cover, a sync leaves it alone, and removing it brings Discogs' back. Kept in `album_covers/` in the data directory with a small copy, as an artist's own picture is; `set-cover` does the same from the command line

**On both pages:**

- **Location rules**: the rules that bear on the artist or album are listed, the deciding one first and marked — an album's own rule, then the artist's, the family's, the cluster's — the others marked as overruled. Without any, the page says so. Rules are changed on the Location rules screen
- **Connections**: opens the Connections screen around the artist; visitors see it too
- **Discogs**: beside Connections, on every tab, a link to the artist's or the release's page on Discogs, in a new tab; visitors see it too. An artist or album not linked to Discogs has none
- **Move…**: opens the Move screen with the album or artist chosen
- **Suggested spot**: the page of an LP that stands on no shelf shows its suggested spot — the shelf (linking to it in Browse/Search), the two albums it would stand between, what the spot goes by (the artist's own albums, its era band, its cluster, the order of the clusters, or a location rule), and how much room the shelf has left — with a button to put it there, and on a full shelf a way to [make room](make-room.md). Moving it to any shelf by hand remains possible below
- **Choosing another spot**: when the artist has no confirmed cluster, the spot says its cluster is proposed from the styles, with a link to choose one. Up to two **other spots** follow, one for each next cluster the styles of the artist's albums point to, the most first, each worked out as if the artist were in that cluster, with its own **Put it there** and **Also put <artist> in <cluster>**, ticked. **Somewhere else…** opens the Move screen with the album chosen, to put it right before or after an album (see [Move](move.md)); also when no spot can be suggested. The Unplaced albums list and the Dashboard say on such a row that the cluster is proposed, linking to the other spots

### Settled along the way

- For listening, Deezer's title must be 80% and the artist 70% alike, and a missing album is looked for again after 30 days
- **Choosing another spot**: two other spots at most, only for an artist without a confirmed cluster (or one from connections), and only clusters the styles point to; confirming the cluster is ticked by default; on a family the other spot is worked out as if every artist of the family were in that cluster, while only the album's own artist is confirmed; next to an album the Move screen offers the cluster only for a single album, not for an artist, family or cluster that moves
- **Listening**: which words make Deezer's album another one (live, remix, soundtrack, tribute, karaoke, instrumental, cover)
