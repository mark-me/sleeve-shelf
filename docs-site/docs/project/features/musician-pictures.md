# Musicians with their picture

| Release | Status | Issue | Related |
| ------- | ------ | ----- | ------- |
| [v0.12.0](../roadmap.md#v0120) | Planned | [#91](https://github.com/mark-me/sleeve-shelf/issues/91) | [Connections](connections.md), [Discogs](discogs.md), [Connections in the user guide](../../user/connections.md) |

## Why

Around one artist, the network shows each artist with their picture, but a musician without an album of their own stays a plain diamond. The musicians who played on the records, such as Paul Chambers, are then the hardest points to recognise.

## What you see

Around one artist, a musician who is a point in the network shows their picture, as an artist does. A musician Discogs has no picture of stays a diamond. Over the whole collection a musician stays a diamond, as an artist stays a dot there.

## Rules

- The picture's address already comes with the lookup the Discogs round makes for each musician, so no extra request to Discogs is needed for it.
- The round stores the pictures of musicians with those of the artists, in `covers/artists/`, and counts them in the same bar of stored images.
- The network draws only pictures kept in the data directory, as it does for artists.
- A musician stays told apart from an artist: no cluster colour, as a musician has no cluster.

## Not included

- A page of their own for a musician: their page stays the Connections screen around them.
- A picture of one's own for a musician.

## Open questions

- How a musician's picture is told apart from an artist's: framed as a diamond, or round with a ring of its own.

## Done when

- [ ] The Discogs round stores the pictures of the musicians looked up, counted in the bar of stored images
- [ ] Around one artist, a musician with a picture shows it; without one, a diamond
- [ ] A musician with a picture is told apart from an artist at a glance
- [ ] The user guide's Connections page says so
