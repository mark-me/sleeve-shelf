---
icon: lucide/menu
---

# The menu, help and notices

| Release | Status | Issue | Related |
| ------- | ------ | ----- | ------- |
| [v0.1.0](../changelog.md#v010) | Released | — | [User guide](../../user/index.md) |

## Why

The app is used for two things: looking something up or finding something to play, and keeping the collection up to date. The menu keeps them apart, and every screen leads to its part of the help.

## What you see

The [user guide](../../user/index.md) describes it as its user meets it.

## Rules

The menu has two blocks: looking things up and finding something to play first, then the upkeep of the collection under a heading of its own, **Manage** (*Beheren*). A visitor sees only the first block. A section opens on its first screen, and its screens are tabs above the page; a section of one screen has none. On a phone the tabs scroll sideways; the current tab is brought into view and an edge fades where more tabs are out of sight. Each section has an icon before its name: a house for Home, a record for Browse / Search, a diagram for Connections, a bar chart for Statistics, a list with checks for the Worklist, a bookshelf for Shelves, an A–Z arrow for Organise, a cloud with an arrow for Discogs, a gear for Settings — from Bootstrap Icons, kept with the app. The name always stays; the tabs have no icons. A tab carries a short name, since the menu names the section and the page has its fuller title: Unplaced, Proposal, Cabinets, Families, Rules. A detail page belongs to a section too: an artist to Organise, an album to Browse / Search.

Looking things up:

- **Home** — where the app opens, for the owner and visitors: looking up and something to play (see [Home](home.md))
- **Browse / Search** — crate-digging view of the collection, following the actual physical shelf order; search by artist, album and song
- **Connections** — how the artists are tied together, as a network to move around in; around one artist, or the whole collection (see [Connections](connections.md))
- **Statistics** — who and what recurs across the collection (see [Statistics](statistics.md))

Manage:

- **Worklist** (*Werklijst*) — what waits for the owner
  - **Dashboard** — overview and open confirmations (see [Dashboard](dashboard.md))
  - **Unplaced albums** — albums without a spot on a shelf (see [Loading a workbook](getting-started.md#initial-load)), so they can be resolved rather than silently dropped. Each LP shows its suggested spot — the shelf, the albums it would stand between, and whether it fits — with a button to put it there; after that the page says where it now stands, with a link. An LP without a spot says why: the artist has no cluster yet, or nothing stands where it could go (see [the sorting](sorting.md#confirmation))
- **Shelves** — the physical cabinets and what stands in them
  - **Layout** — core screen (see [Layout](layout.md))
  - **Move** — an album, artist, family or whole cluster to another shelf, or to where it belongs, with what changes shown first (see [Move](move.md))
  - **Sorting proposal** — generate a proposal, compare it with the current layout, accept or discard it (see [Sorting proposal](proposal.md))
  - **Reorganise** — carry a proposal out step by step, a table full of records at a time (see [Reorganising](reorganising.md))
  - **Showcase** — the samples on display in the top-loaders, and exchanging albums with the shelf (see [Showcase](showcase.md))
  - **Versions** — saved layouts, with the option to put one back (see [Versions](versions.md))
  - **Cabinets & shelves** — manage cabinets and shelves, measure the shelves, and set the album widths (see [Cabinets, shelves and measuring](cabinets-shelves.md))
- **Organise** (*Ordenen* in Dutch) — who belongs with whom and where: what decides how a proposal sorts, in the order they are best gone through
  - **Artists** — the list of artists, and per artist its start year and cluster (see [Artists](artists.md))
  - **Artist families** — the alias groups: accept or turn down suggested families, and manage them by hand (see [Artist families](families.md))
  - **Clusters** — the clusters in their order: reorder, rename, merge, and re-point styles (see [Clusters](clusters.md))
  - **Location rules** — bind a cluster, a family, an artist, or an album to a cabinet (see [Location rules](location-rules.md))
- **Discogs**
  - **Discogs sync** — the Discogs screen: sync or import the collection, fetch styles and original years, confirm proposed matches (see [Discogs sync](discogs.md)). Loading a layout workbook (see [Loading a workbook](getting-started.md#initial-load)) is reached from the bottom of this screen
- **Settings** — the figures and choices kept in `config.yaml`, such as the album widths, the Discogs token and the owner's password; also the light/dark switch, the language and the app's version (see [Settings](settings.md))

**Help**: the user guide is part of the app, under `/help/`. The Docker image builds it with Zensical and carries it, so the help belongs to the version that runs and works offline, and the foot of each page says which version that is; the developer guide and the project pages stay on GitHub Pages. Without a built site — a local run — the help comes from GitHub Pages. *Help* at the end of the menu opens the user guide, and every screen has a **?** beside its tabs that opens the part of the user guide about that screen (Layout → *Layout*, Families → *Artist families*, an artist's page → *An artist's page*, …). Help opens in a window of its own, so the place in the app is kept. **Offline**: the help fetches nothing from elsewhere — Mermaid and GLightbox come with the site and it uses the system's fonts instead of Inter from Google Fonts — so it works without a connection, and only the repository's figures in its header are asked of GitHub; its policy allows no image from elsewhere either. **Screenshots**: the user guide shows seven screens — Home, the Dashboard, a shelf as a grid, an album's page, the connections of one artist, Layout and placing all at once — taken from the owner's own collection by a script, in English, with the covers blurred, and in the light and the dark theme (see [Screenshots and help that follow the theme](theme-in-the-guide.md)). **Tasks, backup and troubleshooting**: three pages of the user guide, *I want to…* (the shortest way for six tasks), *Backup and updating* and *Troubleshooting*, with four screenshots on a phone (measuring, Move, the proposal, Reorganise). The backup is a copy of the data directory made with the app stopped; the app has no backup function of its own. A backup takes the place of the one before only when complete, and one put back is unpacked beside the data first, which is set aside rather than removed. **Pages by subject**: *Connections* is divided by what one wants to do; *Statistics*, *The proposal and reorganising* and *Widths and measuring* (shelves and albums together) are pages of their own; the Dashboard has a part of its own, which its **?** opens, and Measure shelves opens how to measure. **Banner**: the home page of the site, and no other, opens with the banner the README has; its own title stays for screen readers and search engines but is not shown twice, and the line below it, *Digital housekeeping for an analog obsession.*, stays.

**The end of the menu**: below Help, in smaller type, **Log in** or **Log out** (only once a password is set) and the other language, by its own name (*Nederlands*, *English*). Each has its icon, as the sections and Help do — logging in had none, which was an oversight rather than a choice.

**Notices**: a notice after a change ("Saved.", "Moved.", an error) is shown once; reloading the page, going back to it, or opening it later does not show it again. A format is shown with each of its terms once ("LP, Album, RE", not repeated per disc).

**Counters in the menu**: a section shows the total of what waits in its screens, and each tab its own number when something there is waiting for the user — the same counts as the Dashboard's "Waiting for you": LPs without a place (Unplaced albums), artists without a confirmed cluster or start year, or with a new purchase pointing to another cluster (Artists), suggested families not yet looked at (Artist families), location rules the layout suggests (Location rules), shelves filled beyond their measured width (Cabinets & shelves), and matches to confirm plus albums no longer in the Discogs collection (Discogs sync). An item with nothing waiting shows no number.

An artist's page is reached from Layout (the name on a block) and from Browse/Search (the name on a row); an album's page from its title in Browse/Search, in the Unplaced albums list, and on its artist's page (see [An album's page](album-page.md)).

**The foot of every page** says where the data comes from, for a visitor too: "Data provided by Discogs.", with a link, and the notice that the app is not affiliated with Discogs. The page of an album and of an artist has the first of these at the top as well, linked to that release or artist on Discogs. Both are the words the Discogs API terms ask for, so they stay in English in either language. The documentation, the help and the README have them too.

### Settled along the way

- **The menu in two blocks**: only the upkeep has a heading, *Manage*, as the first block is what the menu always showed first; Settings stands in that block, at its end; Browse / Search, Connections and Statistics are sections of their own, without tabs, rather than tabs of one section; the Dashboard keeps its name as the first tab of the Worklist; the Discogs sync is a section of its own, named Discogs
