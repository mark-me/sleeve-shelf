---
icon: lucide/smartphone
---

# On a phone, installable, light and dark

| Release | Status | Issue | Related |
| ------- | ------ | ----- | ------- |
| [v0.3.0](../changelog.md#v030) | Released | — | [User guide](../../user/getting-started.md) |

## Why

The app is used standing at the cabinets, phone in hand, so it has to work well on a phone and open like an app of its own.

## What you see

The [user guide](../../user/getting-started.md) describes it as its user meets it.

## Rules

- **Light and dark theme**: follows the device's system preference by default, with a manual toggle to override it. The preference is remembered per device (browser-local), not synced across devices or stored in `config.yaml`
- **Responsive / mobile-friendly**: the whole app is usable on a phone, but this matters most for the [Browse/Search](browse-search.md) screen — browsing is something you'd realistically do standing in front of the actual shelves, phone in hand
- **Installable (PWA)**: the app has a web app manifest and icons, so it can be put on the home screen of a phone and then opens as an app of its own, without the browser's address bar, on Home. Browsers only offer this over HTTPS (or on `localhost`); HTTPS is arranged outside the app, for instance by Tailscale or a reverse proxy. There is no service worker and no offline use: every page comes from the server
- **App icon**: a black record with a red label sliding out of an orange sleeve, as in the README banner, standing on a dark blue shelf, on a cream ground — dark would hide the record. It comes in two drawings: a plain one for 16 and 32 pixels (browser tab) and one with grooves and a sheen from 64 pixels up. The sources are `assets/icon.svg` and `assets/icon-small.svg`; the PNGs in `web/static/icons/` are made from them, the one for iOS without rounded corners (iOS rounds it itself) and the maskable one with the drawing inside the safe zone. On a dark ground, such as the menu next to the app's name, the icon keeps its own cream tile, so the record stays visible
