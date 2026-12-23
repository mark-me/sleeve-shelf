---
icon: lucide/share-2
---

# Connections

How the artists in your collection hang together. Visitors can look at the connections too.

## 🕸️ Connections

![The connections of one artist, with its picture in the middle](../images/screens/connections.png#only-light)
![The connections of one artist, with its picture in the middle](../images/screens/connections-dark.png#only-dark)

**Connections** shows how the artists in your collection are tied together, as a network you can move around in. Every point is an artist: bigger with more albums, coloured by its cluster (grey means no cluster yet). Every line is a tie.

There are three ways to look:

- **The whole collection**, when no artist is chosen: everyone with a tie.
- **[Around one artist](#look-around-one-artist)**: the artist in the middle, with everyone tied to it.
- **[The way to another artist](#find-the-way-to-another-artist)**: how two artists hang together.

On the whole collection *Same song* starts switched off, as it ties nearly every jazz artist to every other. Names appear as you zoom in. Placing everyone takes a moment; the network says so while it loads.

## 👆 Move around the network

- **Tap an artist** to light it up with its ties. The rest fades, and the line under the network says who it is. On the whole collection the network zooms in to it.
- **Tap it again**, or press **Put in the middle**, to look around that artist.
- **Tap a line** to see what ties the two.
- **Tap the background** to light everything up again.
- **Drag** to move around, and **pinch** or scroll to zoom. **Show everything** fits the network back on the screen.
- **Tap a cluster** in the list under the network to light up its artists.

While you type in the search field, the artists of the network are offered: choosing one lights it up, or opens its connections when it is not in view.

On a phone a finger on the network moves the network rather than the page, so it stands a little lower there. **Full screen** gives it the whole screen until you press **Close**.

## 🎷 Look around one artist

Search an artist on the screen, or press **Connections** on an artist's page. The artist stands in the middle with everyone tied to it around it; those tied by more than a song stand closest.

- **Two steps out** adds whom those are tied to, by anything but a song, or the network would hold most of your jazz.
- Every artist shows its **picture**, with its cluster's colour round it. A joint billing, which has no picture of its own, borrows that of an artist it names, with a dashed ring.
- A **musician** shows their picture framed as a diamond, so you tell them from the artists at a glance; one Discogs has no picture of stays a plain diamond.
- **Your way here**, above the heading, holds the artists you put in the middle one after another, and takes you back. Switches you change stay as you set them along the way.

**Find records to pull from the shelf.** Below the network the same ties are listed, with the songs two artists share. Each tie's albums are folded away under their number; lighting up an artist offers **Its albums in the list**. They are:

- the other artist's albums, each with the songs it shares, who is credited on it and where it stands. When a song or a credit is all that ties the two, only the albums it is on;
- the albums of the artist in the middle with a shared song or the other's credit.

Choosing where an album stands opens its shelf with the album marked.

## 🛤️ Find the way to another artist

Around one artist, search a second one under *The way to another artist*. The network then shows only the artists between the two, and the list the steps one by one. *Tom Waits › Nina Simone › Chet Baker*: who would have thought.

It is the shortest way along the ties switched on: through bands, names, families and credits where it can, through shared songs and labels where it must.

## 🪢 What ties two artists

The switches above the network show or hide each kind of tie.

| Line | What ties the two |
| --- | --- |
| **Member** | a person in a band, as Discogs lists it |
| **Other name** | another name of the same artist, as Discogs lists it |
| **In the name** | one name inside the other: *Chet Baker Quartet* and *Chet Baker*, *Duke Ellington & John Coltrane* and both. If that misleads — Moondog Jr. only took his name from Moondog — press **Not related** at that artist in the list; **Undo** below the list takes it back |
| **Family** | both are in one [artist family](sorting.md#artist-families) |
| **On the record** | one is credited on an album of the other as musician, singer, arranger, conductor or producer: Bud Powell on Charlie Parker's *Massey Hall* |
| **Musician** | a musician or singer without an album of their own, on five or more of your albums: a diamond, with a line to the artist of each, and a *band* line to every band of your collection they are a member of — Percy Heath to the Modern Jazz Quartet. Band members on their own band's albums and producers don't count as playing on it |
| **Same label** | albums of both on one record label — of your own pressing, so a reissue label counts too. Starts switched off. Labels that reissue others' records tie no one; which those are is a list under [Settings](settings.md) |
| **Same song** | albums of both have the same song — *Summertime*, *'Round Midnight*; the more songs, the thicker the line |

**Musicians** are points too, besides the artists in your collection. They have no artist page, but tapping one shows the albums they are on. Their pictures come with the fetch run, which stores them with the artists' pictures.

Members and other names are known once the fetch run has fetched the artists from Discogs; songs and credits once it has fetched the releases.

## 🎼 When two songs are the same

- **The title** is compared without case, accents and what stands between brackets at the end, so *'Round Midnight (Take 2)* is *Round Midnight*.
- **Titles that say nothing**, such as *Intro* or *Interlude*, tie no one, and neither do compilations (*Various*).
- **Who wrote it** tells two songs of the same title apart, as Discogs lists it: Bud Powell's *Yesterdays* (Jerome Kern) and Guns N' Roses' are different songs, so they tie no one.
- **Without a writer**, often on old jazz records, the song counts when every other song of that title in your collection is the same one.

The writers come with the fetch run; until it has run once, the title alone decides.
