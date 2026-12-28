---
icon: lucide/history
---

# Changelog

What changed for the user, per release, the newest first. What is on the main branch but not released yet is under **🚧 Unreleased**.

## 🚧 Unreleased

### 🩹 Fixed

- **The help loads nothing from outside**: on each page it still asked GitHub how many stars the project has. The number is gone from its header

## 📦 v1.0.0 {#v100}

<span class="md-tag">Release</span>

**🗓️** 2026-12-23

### ⚠️ Update notes

- **The image**: if you follow a tag such as `0.13`, it stays at that version. Change it to `latest`, or to `1` to follow every release up to 2.0.0. Your data needs nothing: it is read as it is

### ✨ Added

- **Updating is tested**: before a release, the data of every release from v0.11.0 on is opened with the new version, to check that your albums, layout, versions, proposal and settings are all still there ([#96](https://github.com/mark-me/sleeve-shelf/issues/96))
- **The user guide in the dark**: its screenshots show the app in the theme you read the guide in, and the help opened from the app has the theme of the app ([#157](https://github.com/mark-me/sleeve-shelf/issues/157))
- **An album's original year** can be filled in or corrected on its **Manage** tab. A year you save is confirmed: a sync leaves it alone. Emptied, it goes back to the year from Discogs ([#154](https://github.com/mark-me/sleeve-shelf/issues/154))

### 🔄 Changed

- **Visitors get covers and artist pictures straight from Discogs**, no longer the copies stored with your data, as Discogs licenses its images for personal use only. Pictures and covers you added yourself they see as before. In the network of Connections they see dots in place of Discogs' pictures ([#101](https://github.com/mark-me/sleeve-shelf/issues/101))
- **The covers and pictures in the user guide's screenshots are blurred**, for the same reason ([#101](https://github.com/mark-me/sleeve-shelf/issues/101))

### 🩹 Fixed

- **The user guide says what the app does**, checked page by page. Put right, among others: a location rule does not keep other albums out of its cabinet, what **Different** does with a match, and when a version is saved. New in it: merging clusters ([#97](https://github.com/mark-me/sleeve-shelf/issues/97))
- **Texts in the app** that said something else than it does: a rule does not keep other albums out of its cabinet, a workbook adds albums the app does not know yet, a bundle such as “CD + LP” counts in a sync too, when a version is saved, and that a proposal keeps the order your artists and albums stand in ([#153](https://github.com/mark-me/sleeve-shelf/issues/153))
- **Artists are shown without the number** Discogs puts behind a name it has more than once: *Morphine*, not *Morphine (2)*. Only when two artists in your collection would then have the same name does the number stay. Searching finds them by either ([#155](https://github.com/mark-me/sleeve-shelf/issues/155))

## 📦 v0.13.0 {#v0130}

<span class="md-tag">Release</span>

**🗓️** 2026-12-23

### ⚠️ Update notes

- **The image**: the tag `main` stays at the code from before this release. If you run it, change the tag to `latest` in your Compose file, or to `0.13` to follow the fixes of this version only

### ✨ Added

- **Album widths**: tick the measured shelves that are really full, and the app works out the figures it estimates album widths with, to accept or not. All three change by the same factor ([#139](https://github.com/mark-me/sleeve-shelf/issues/139))
- **Suggested spot**: on a full shelf, **Make room…** names the few albums to pass on to the shelves next to it, so a new album fits without a new layout. The order of the albums stays the same, and nothing moves until you say so ([#142](https://github.com/mark-me/sleeve-shelf/issues/142))
- **Proposal**: choose between a strict and a calm one. Strict sorts the whole collection over all cabinets, as before; calm leaves each album in its own cabinet and sorts within it, so far fewer records move. Your last choice is ticked the next time ([#86](https://github.com/mark-me/sleeve-shelf/issues/86))
- **Proposal**: each shelf says how many albums stay, come and leave, and opens to which ones, from where and to where. For the albums that do not fit it says how wide they are together, and it lists those a location rule binds to a full cabinet apart ([#141](https://github.com/mark-me/sleeve-shelf/issues/141))

### 🔄 Changed

- **The image**: `latest` is the newest release, no longer the newest code on the main branch, and the tag `main` is no longer updated. Each release also gets the tag of its version without the patch number, such as `0.12`, which follows the fixes of that version. Both are built again every Monday, so they get the security fixes of Debian, the image's base, between releases; a tag such as `0.12.0` stays the image it was released as
- **Help**: the help in the app is the user guide alone, and the foot of each page says which version of the app it belongs to. The developer guide and the project pages are on [the documentation site](https://mark-me.github.io/sleeve-shelf/)
- **App icon**: the record has a red label, so it stands out from the orange sleeve, also in a browser tab. A phone with the app on its home screen can show the old icon for a while
- **Colours**: the app has the colours of its banner. The menu is orange in the light theme and black with an orange edge in the dark one; links and counts are red. Links and small text are easier to read in the light theme
- **Clusters**: a cluster has its colour from Connections and Layout in Browse too, and wherever its name stands on the pages of artists, albums and clusters. Its name in the overview on Layout is black on a light colour

### 🩹 Fixed

- **Discogs**: every page says at its foot that the data is provided by Discogs and that the app is not affiliated with it, as the terms of the Discogs API ask. On the page of an album or artist the link to Discogs says so too ([#143](https://github.com/mark-me/sleeve-shelf/issues/143))
- **Letters**: the app carries its own letters instead of loading them from Google. It looks the same without an internet connection, and the browser no longer contacts Google
- **Families**: a band named after its leader, such as The Oscar Peterson Trio, is no longer suggested as the family of someone else who played in it, and no longer decides the cluster proposed for them ([#85](https://github.com/mark-me/sleeve-shelf/issues/85))

## 📦 v0.12.0 {#v0120}

<span class="md-tag">Release</span>

**🗓️** 2026-12-22

### ✨ Added

- **Layout**: a switch sets what to drag: albums or artists on your shelves, and in the proposal also whole families and clusters. In the proposal, what stands behind a dragged block moves on along all cabinets; what runs off the last shelf is left without a place, and Layout says how many. Dragging a family or cluster out of the cabinet its rule binds it to asks whether the rule moves along. Undo puts all of it back, and after dragging a cluster its new order can be kept for good.
- **Connections**: around one artist, a musician shows their picture, framed as a diamond. The Discogs round stores the pictures of the musicians with those of the artists.

### 🔄 Changed

- **Location rules** no longer reserve their cabinet: a proposal puts what a rule binds in its cabinet and fills the room left there with the rest of the albums. A cabinet that should hold only what you put in it is kept outside the sorting instead.
- **The user guide** follows the menu of the app, in four parts (Start, Looking things up, Managing the collection, Keeping it running), with a page of their own for Home and the Worklist.

### 🩹 Fixed

- The `load` command, loading a workbook over a collection, names the albums that lost their place, with where each stood, and those that were added.
- Loading a workbook over a collection: the preview names the albums that would lose their place, with where each stands now, and those that would be added, before anything is loaded.
- Before there is a collection, the menu offers the help, opening at the first start, and the choice of language; on a phone its button opened nothing.
- A workbook missing its sheet or a column, and a Discogs export missing a column, is now reported in the language of the app, with the sheet and columns it lacks.
- The `load`, `import-discogs`, `set-picture` and `set-cover` commands say in one line why they cannot read a file, without a traceback.

## 📦 v0.11.0 {#v0110}

<span class="md-tag">Release</span>

**🗓️** 2026-11-29

### ✨ Added

- **Reorganise**: carry out an accepted proposal step by step, never with more records out than fit on the table, in rounds that can be spread over days.
- **The proposal in three steps**: look, adjust, carry out.
- **Move in the proposal too**: an album, artist, family or cluster moves in a waiting proposal as it does on the shelves.
- **All cabinets at a glance** on top of Layout: every shelf as a strip, coloured by cluster. A tap on a colour shows that cluster on every shelf.
- **Measure shelves**: one page with every shelf in walking order, to enter its inside width standing at the cabinet.
- On Move, *Larger:* makes what is moved its artist, family or cluster with one tap, and Layout's ⋮ leads to Move.
- In Connections, a musician is tied to the bands they are a member of, and to a band their own records name.
- The user guide explains the Dashboard, the tasks, backing up and updating, and what to do when something goes wrong.

### 🩹 Fixed

- A failed backup, restore or change no longer loses other data, and a move is saved together with the cluster it confirms, or not at all.
- Move says when a chosen album has no place yet, and a move meant for a proposal that is gone is refused.
- Quick moves in Layout show only the latest overview.
- Settings in `config.yaml` written by hand are read as numbers and yes/no.

### 🔒 Security

- A photo that would take too much memory is refused before it is decoded.
- HTML from the server is put in place without `innerHTML`.

## 📦 v0.10.0 {#v0100}

<span class="md-tag">Release</span>

**🗓️** 2026-11-10

### ✨ Added

- **Which one is this?** On Home, take a photo of a sleeve: the app recognises it among your covers and says where it goes back.
- **Home**: the app opens on a page with a search, *From the shelf today*, albums from fifty years ago and what you added last.
- **Another spot** for an album without a place: up to two more spots, one per other cluster its styles point to, or *Somewhere else…* through Move.

### 🔄 Changed

- **Location rules** no longer reserve their cabinet: a proposal puts what a rule binds in its cabinet and fills the room left there with the rest of the albums. A cabinet that should hold only what you put in it is kept outside the sorting instead.

- The menu has two blocks: looking things up first, keeping the collection up to date under *Manage*.
- The help works offline, and the user guide shows the screens.
- Logging out leads to Home.

### 🩹 Fixed

- Visitors no longer see links that only lead to the login.
- Placing an album in another cluster accepts only the spots the page offers.

### 🔒 Security

- The Docker image takes Debian's security fixes when it is built.

## 📦 v0.9.0 {#v090}

<span class="md-tag">Release</span>

**🗓️** 2026-11-02

### ✨ Added

- A shelf and search results as a list or a wall of covers.
- **Undo** after a move on Layout.
- **Place all at once**: every waiting album at its suggested spot, to untick or place in one go.
- A cover of your own for an album, under *Manage* or with `set-cover`.
- Walk along the shelves with the arrow keys or a swipe, on a shelf and on an album's page.

### 🔄 Changed

- **Location rules** no longer reserve their cabinet: a proposal puts what a rule binds in its cabinet and fills the room left there with the rest of the albums. A cabinet that should hold only what you put in it is kept outside the sorting instead.

- An album's page starts with where it stands, and the menu has a search field on every page.
- Connections, Statistics, Layout and an album's statistics load faster.

## 📦 v0.8.0 {#v080}

<span class="md-tag">Release</span>

**🗓️** 2026-10-30

### ✨ Added

- **Connections**: a network of how the artists are tied together, with the albums behind each tie and the shortest way between two artists.
- **Statistics**: who is on the most records, the most recorded songs, the labels, and who holds the collection together.
- Tell the app that two names are not related.

### 🔄 Changed

- **Location rules** no longer reserve their cabinet: a proposal puts what a rule binds in its cabinet and fills the room left there with the rest of the albums. A cabinet that should hold only what you put in it is kept outside the sorting instead.

- An artist's page has two tabs, an album's three, with what you can change under *Manage*.
- An album's title leads to its page nearly everywhere, and both pages link to Discogs.
- Songs of the same title are told apart by their writers.

## 📦 v0.7.0 {#v070}

<span class="md-tag">Release</span>

**🗓️** 2026-10-25

### ✨ Added

- **Move**: an album, artist, family or cluster to a shelf or to where it belongs, from one screen.
- **Search by song**, with tracklists from the Discogs round.
- **Dutch**, following the browser's language or chosen per device.

### 🔄 Changed

- **Location rules** no longer reserve their cabinet: a proposal puts what a rule binds in its cabinet and fills the room left there with the rest of the albums. A cabinet that should hold only what you put in it is kept outside the sorting instead.

- One Discogs round from one button, showing each step.
- A proposal keeps albums on their shelf where it can, and leaves room on each shelf.
- Within a band and within an artist, the owner's order is kept.
- A joint billing goes with the artist it names who has the most albums.
- The sideman limit is a setting, and four bands.
- *Sorting* is called *Organise*.

### 🔒 Security

- A login holds a random key made anew with every password.
- A page that goes back only follows a path within the app, and names and titles are read in linear time.
- Pillow 13.

## 📦 v0.6.1 {#v061}

<span class="md-tag">Release</span>

**🗓️** 2026-10-17

### ✨ Added

- **Visitors and the owner's login**: with a password set, visitors may look the collection up, and everything else asks for the login.
- **Listen** to an album: Deezer previews and Discogs videos, also from Browse.
- The help is served within the app.

### 🔒 Security

- The browser may load only what the app names, and a change from another site is refused.
- Visitors are limited per address, logins are logged, and a trusted proxy can say who a visitor is.
- The packages and the Docker image are scanned for known vulnerabilities.

## 📦 v0.6.0 {#v060}

<span class="md-tag">Release</span>

**🗓️** 2026-10-16

No changes: the same code as v0.5.0.

## 📦 v0.5.0 {#v050}

<span class="md-tag">Release</span>

**🗓️** 2026-10-16

### ✨ Added

- A user guide and a developer guide, published on GitHub Pages.
- **Families from Discogs**: members, groups and aliases suggest a family for one person under several names.
- **A cluster from connections** for an artist without a confirmed one.
- **A suggested spot** for a new purchase, in the layout as it stands.
- **Suggested location rules** from the layout as it stands.
- Covers and artist pictures are stored in the data directory.
- Your own artist pictures.
- A notice when a purchase would move an artist to another cluster.

### 🔄 Changed

- **Location rules** no longer reserve their cabinet: a proposal puts what a rule binds in its cabinet and fills the room left there with the rest of the albums. A cabinet that should hold only what you put in it is kept outside the sorting instead.

- A menu in five parts with tabs, and four linked tiles on the Dashboard.
- Search while typing on Browse and Artists.
- On a touch screen, hold a block before dragging it.
- Albums gone from Discogs are kept without asking again.

## 📦 v0.4.0 {#v040}

<span class="md-tag">Release</span>

**🗓️** 2026-10-09

### ✨ Added

- **Showcase**: a sample of an artist's albums in a top-loader, exchanged one for one with the shelf.
- Artist pictures, on the Artists list and an artist's page.
- Clearer progress while fetching from Discogs, and taking a sync over.

### 🩹 Fixed

- Album ids were used again after a Discogs sync.
- The app could not start without a workbook.

## 📦 v0.3.0 {#v030}

<span class="md-tag">Release</span>

**🗓️** 2026-10-09

### ✨ Added

- Install the app on a phone's home screen.
- Steps on the Dashboard.

## 📦 v0.2.0 {#v020}

<span class="md-tag">Release</span>

**🗓️** 2026-10-09

### ✨ Added

- **Sync with Discogs** through its API.
- Album covers.
- A confirmation before an album that left Discogs is removed.

## 📦 v0.1.0 {#v010}

<span class="md-tag">Release</span>

**🗓️** 2026-10-08

### ✨ Added

- Load a layout from a workbook, and browse and search it in shelf order.
- Unplaced albums stay visible.
- Import a Discogs export and fetch styles and original years.
- Cabinets and shelves, families, location rules and clusters.
- A sorting proposal, adjustable by hand.
- A Docker image.
