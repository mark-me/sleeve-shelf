---
icon: lucide/palette
---

# Colour in the app

| Release | Status | Issue | Related |
| ------- | ------ | ----- | ------- |
| [v0.13.0](../roadmap.md#v0130) | Planned | [#131](https://github.com/mark-me/sleeve-shelf/issues/131) | [The menu, help and notices](navigation.md), [Browse and search](browse-search.md), [Connections](connections.md) |

## Why

The banner and the icon have an orange sleeve, a black record, a red label and a cream background. The app itself uses navy, grey and one orange, so it looks monochrome and does not look like it belongs to them.

That one orange also does too much. It marks the menu item you are on, links, counts and progress alike, and as text on the light theme it is hard to read: its contrast with the page is 2.0 to 1, where 4.5 to 1 is the accepted minimum. The grey of the smaller text, at 3.9 to 1, falls short too.

This is the app now, the light theme above the dark one:

![The Dashboard now: a navy menu, orange links and counts, grey text](../../images/designs/app-colours-now.webp)

## What you see

To be chosen from the proposals below. A and B exclude each other; C goes with either of them, or stands alone. The pictures are the app itself with changed colours, the covers left out.

### A · Red as a second colour

The menu stays navy. Links, main buttons, play buttons and counts turn the red of the label; orange is left for where you are and for progress.

![Proposal A: the navy menu, with red links, a red main button and red counts](../../images/designs/app-colours-a.webp)

- **For**: the smallest change, and each colour gets one job.
- **Against**: a red main button can look like a warning or like *Delete*. The app still looks much as it does now.

### B · The menu as the sleeve

In the light theme the menu is the orange of the sleeve with black text, the item you are on is black, and the page is the cream of the banner. Main buttons are black; links and counts are red. In the dark theme the menu is black with an orange line along its edge, and the item you are on and the main buttons are orange.

![Proposal B: an orange menu on a cream page, and a black menu with an orange edge in the dark theme](../../images/designs/app-colours-b.webp)

- **For**: the app looks like its banner and icon at first sight. Red stays small, as on the record, so no main button looks like a warning.
- **Against**: the largest change. The orange menu is always in view, and next to colourful covers that can be a lot. On the cream page the red of the picture falls just short of the contrast under Rules (4.45 to 1), so it becomes slightly darker when built.

### C · Clusters in their colour

Each cluster already has a colour of its own in Connections and in Layout. Browse and the cluster labels elsewhere get the same one: a tint behind the cluster's heading and a stripe along its albums.

![Proposal C: cluster headings in Browse with their own tint and a stripe along the albums](../../images/designs/app-colours-c.webp)

- **For**: the colour means something. It shows where one cluster ends and the next begins, and it is the same on every screen.
- **Against**: screens without clusters stay as they are. With 37 clusters some colours are close to each other, so the name remains what tells them apart.

### The letters

A separate choice, possible with each proposal: headings, the name in the menu and the large figures in Anton, the letters of the banner.

![The Dashboard with its headings and figures in the heavy, narrow letters of the banner](../../images/designs/app-colours-letters.webp)

- **For**: a stronger tie with the banner.
- **Against**: heavy, narrow letters read less easily, above all in long headings on a phone.

### Recommended

B with C, and the letters as they are. B gives the app the look of its banner, C puts colour where it helps to find a record, and the current headings read better than Anton.

## Rules

Whichever proposal is chosen:

- Text has a contrast of at least 4.5 to 1 with what is behind it, in the light and the dark theme. That includes links and the smaller grey text.
- Orange is never the colour of text on a light background.
- Colour is never the only sign: a link in running text is underlined, a cluster has its name, a full shelf says so.
- An error and an over-full shelf stay recognisable next to the new red: they always come with words.
- A cluster has the same colour on every screen, the one it already has in Connections.
- The colours of the installed app and of the browser's bar follow the menu.

## Not included

- Choosing colours yourself, for the app or per cluster.
- Another layout of the screens: only colours change, and the letters if chosen.
- The colours of the documentation site.

## Open questions

- **Which proposal**: A or B, with or without C, or C alone? With C alone, links still get a colour that can be read.
- **The red of errors**: may it stay close to the red of links, or should errors get a darker red?
- **The letters**: keep them, or use Anton for headings and figures? The app would carry Anton itself, as [D6](../decisions.md#d6) rules out fonts from elsewhere.

## Done when

- [ ] The open questions are answered, and this page describes only what was chosen
- [ ] Every screen uses the chosen colours, in the light and the dark theme, on a computer and on a phone
- [ ] A test checks the contrast of each pair of text and background colour in both themes
- [ ] The installed app and the browser's bar have the colour of the menu
- [ ] The screenshots of the user guide and the README are taken again
- [ ] The changelog names the change
