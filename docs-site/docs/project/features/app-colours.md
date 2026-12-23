---
icon: lucide/palette
---

# Colour in the app

| Release | Status | Issue | Related |
| ------- | ------ | ----- | ------- |
| [v0.13.0](../roadmap.md#v0130) | Done | [#131](https://github.com/mark-me/sleeve-shelf/issues/131) | [The menu, help and notices](navigation.md), [Browse and search](browse-search.md), [Connections](connections.md) |

## Why

The banner and the icon have an orange sleeve, a black record, a red label and a cream background. The app itself used navy, grey and one orange, so it looked monochrome and did not look like it belonged to them.

That one orange also did too much. It marked the menu item you are on, links, counts and progress alike, and as text on the light theme it was hard to read: its contrast with the page was 2.0 to 1, where 4.5 to 1 is the accepted minimum. The grey of the smaller text, at 3.9 to 1, fell short too.

This is how the app was, the light theme above the dark one:

![The Dashboard before: a navy menu, orange links and counts, grey text](../../images/designs/app-colours-now.webp)

## What you see

The app has the colours of its banner. In the pictures the covers are left out; the light theme is above the dark one.

**The menu is the sleeve.** In the light theme it is orange with black text, the item you are on is black, and the page is the cream of the banner. In the dark theme the menu is black with an orange line along its edge, and the item you are on is orange.

**Main buttons** are black in the light theme and orange in the dark one. **Links, play buttons and counts** are the red of the record's label; on the orange menu a count is black, except on the item you are on. Progress stays orange.

![The Dashboard: an orange menu on a cream page, and a black menu with an orange edge in the dark theme](../../images/designs/app-colours-dash.webp)

**Clusters have their colour.** The colour a cluster already has in Connections and in Layout is also in Browse, as a tint behind the cluster's heading and a stripe along its albums, and on the cluster's name on the pages of artists, albums and clusters. In the grid of covers only the heading has it.

![Browse: cluster headings with their own tint and a stripe along the albums](../../images/designs/app-colours-browse.webp)

## Rules

- Text has a contrast of at least 4.5 to 1 with what is behind it, in the light and the dark theme. That includes links and the smaller grey text.
- Orange is never the colour of text on a light background.
- Colour is never the only sign: a link in running text is underlined, a cluster has its name, a full shelf says so.
- An error and an over-full shelf always come with words. They have a red of their own, darker than that of links in the light theme and pink in the dark one.
- A cluster has the same colour on every screen, the one it already had in Connections. It goes by the cluster's place in the order, so moving a cluster changes colours. Text on a cluster's colour is black or white, whichever reads better.
- The browser's bar has the colour of the menu, in either theme. An installed app has one colour, that of the light theme.

## Not included

- Choosing colours yourself, for the app or per cluster.
- Another layout of the screens: only colours change.
- Other letters: those of the banner are heavy and narrow, and read less easily in headings, above all on a phone.
- Red main buttons: they can look like a warning or like *Delete*.
- The colours of the documentation site.

## Open questions

None left: out of the proposals, Mark chose the menu as the sleeve together with the clusters in their colour, and the letters as they are, on 2026-12-23.

## Done when

- [x] Every screen uses the chosen colours, in the light and the dark theme, on a computer and on a phone
- [x] A test checks the contrast of each pair of text and background colour in both themes
- [x] The installed app and the browser's bar have the colour of the menu
- [x] The screenshots of the user guide are taken again
- [x] The changelog names the change
