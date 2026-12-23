---
icon: lucide/mic-vocal
---

# Artists and an artist's page

| Release | Status | Issue | Related |
| ------- | ------ | ----- | ------- |
| [v0.1.0](../changelog.md#v010) | Released | — | [User guide](../../user/albums-and-artists.md) |

## Why

Each artist's cluster and start year decide where its albums stand. The Artists screen is where they are checked and set, and an artist's page shows what the collection holds of it.

## What you see

The [user guide](../../user/albums-and-artists.md) describes it as its user meets it.

## Rules

- **List**: every artist with its cluster, start year, family, and number of albums; searchable by name. Long names wrap so every column stays in view; on a phone the list shows name, cluster and number of albums, and family and start year from wider screens up. **One letter at a time**: without a search or filter the list shows the artists of one letter, chosen from a row A–Z ("#" for names starting with a digit or another sign; accents left off), starting at the first letter that has artists. A name is listed under the letter it sorts by, so "The Stooges" under T. Searching, "To check" and a cluster filter look through all artists. A cluster the app proposed is marked "proposed", a start year taken from the albums is marked "from albums"
- **Names without Discogs' number**: Discogs puts a number behind a name it has more than once (*Morphine (2)*), also within a joint billing (*Them (3) Featuring: Van Morrison*). Every screen leaves it out, unless two artists in the collection would then have the same name. The name itself is kept as Discogs has it, as matching goes by it; a search, a family and `set-picture` take either. A new family named after an artist gets the name as shown
- **To check**: a filter for the artists whose albums are sorted but that have no confirmed cluster or no start year of their own, and for the artists a new purchase points to another cluster. A proposed cluster can be confirmed straight from the list
- **A new purchase points to another cluster** (see [the sorting](sorting.md#confirmation)): in the list such an artist carries a mark naming the cluster the styles now point to, linking to its page. There a notice names the purchases, the cluster the styles point to and the cluster the artist stands in, with two actions: keep the artist where it is, or move it. Nothing changes until one is chosen
- **One artist**: the start year can be set or cleared — cleared, the earliest original year among the artist's albums is used again — with a link that looks the artist up on Wikipedia to verify it. The cluster is chosen from the existing clusters, or a new one is named (an artist's own cluster, for example); the screen also shows which cluster the Discogs styles of the albums point to. Saving a cluster confirms it; choosing none lets the app propose one again
- **Related artists**: every artist's page lists whom Discogs connects the artist to among the artists in the collection — its other names, the bands it is a member of, and its members when it is a band — each with its cluster and a link to its page. This is shown for every artist, with a confirmed cluster or not, and whether or not the connection is used for a cluster or a family. Members and bands outside the collection are not shown: only their Discogs ids are kept, not their names. An artist without such connections has no section
- **Cluster by connection**: for an artist without a confirmed cluster that Discogs connects to artists with one, the page says which cluster that points to and names the connected artists, each linking to its page. For a close connection it says a sorting proposal goes by it, before the styles; for a loose one that it is an indication only and the proposal goes by the styles. What the styles point to is shown next to it (see [the sorting](sorting.md#clusters))
- **Own picture**: the user can add a picture of an artist — for an artist Discogs has none of, or instead of the one from Discogs. The artist's page has a Picture section to upload an image (JPEG, PNG, GIF or WebP, at most 5 MB), replace it, or remove it again, after which the Discogs picture shows once more. The user's own picture goes before the one from Discogs everywhere a picture is shown. On upload a small copy is made at once (a JPEG of at most 300 px on its longest side, turned upright, transparency laid on white): the artists list and the artist's page show that copy, and only the pop-up fetches the picture in full. A file that starts like an image but cannot be read as one is refused. A picture uploaded before this existed gets its small copy the first time it is shown. For when a browser cannot upload there is a command: `python -m sleeve_shelf set-picture "<artist>" <image>`
- **Picture**: next to the artist's name stands its picture from Discogs, at 150 px, once a sync has named the artist and the pictures were fetched (see [Discogs](discogs.md)). It is a button that opens the full picture in a pop-up, exactly as an album cover does; the full picture is only fetched when the pop-up opens. An artist without a picture has the page without one. The list shows each artist's picture as a small square before the name, the way a shelf shows covers: an artist without one keeps the space, and while no artist in the list has a picture none is shown
- The page lists the artist's albums with year, format, and where each stands, and is reached from the artist name in Browse/Search. This is the artist half of the Detail screen described further down
- Like families and clusters, these are sorting inputs: they change the next proposal, not the current layout

### An artist's page

**The artist** is the Artists screen's page for one artist (see above). **Two tabs**: **Artist** comes first and holds what the artist is; **Manage**, the owner's only, holds start year and cluster, location rules, moving and the picture. Albums have no tab of their own, as 481 of 664 artists have one album. A visitor sees no tabs, only the first. What waits for the owner is said on the first tab with a link, and the Artists list leads an artist needing something straight to Manage; saving stays on Manage. On a wide screen the albums and related artists stand on the left and the figures on the right; on a phone the figures come first, as one column.

**The figures on the Artist tab**: the number of albums and the artist's place in the collection (shared where others have as many; none for *Various*), and how many centimetres of shelf on how many shelves what stands takes. **Styles**: from three albums (88 artists) horizontal bars of the albums per Discogs style, sorted, the first six and how many more, saying an album can have several; below that the styles as labels. A spider diagram was weighed and left out: the styles have no order that would make its shape mean anything, and an artist has from one to 21 of them. **Through the years**: from three albums, a column per year from the first to the last, so gaps show. **Recurring on the records**: who is credited on two or more of the artist's albums, at most six, with their roles and linking to their page if they have one. **Also on**: albums of others the artist is credited on, at most eight and how many more.

Besides that the page holds: cluster with its confirmation status and the action to correct it, start year and era band, family (a link to the Families screen for the owner, its name alone for a visitor, who may not open that screen), and the artist's albums with year, format, and where each stands. Each album links to its own page.

### Settled along the way

- **Artist pictures** are fetched by the fetch run rather than when an artist's page is opened. An artist whose releases are all shared with others ("A & B") is never named on Discogs and gets no picture from it; the user can add one by hand (see Artists)
