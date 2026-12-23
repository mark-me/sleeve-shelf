---
icon: lucide/life-buoy
---

# Troubleshooting

## 🚪 I cannot log in

- **The password is accepted, but I am not logged in.** The login is only kept over HTTPS, or on the machine itself. Open the app by its `https://` address. On a home network without HTTPS you can set `SLEEVE_SHELF_HTTP_LOGIN=1` and restart, but then the password crosses the network unprotected.
- **Too many attempts.** Wait the number of seconds shown. Behind a proxy, set `SLEEVE_SHELF_PROXIES=1`: without it everyone seems to come from one address, and someone else's wrong passwords make you wait.
- **I forgot the password.** Set a new one [on the server](settings.md#visitors-and-your-password).
- **My other device was logged out.** Changing the password does that.

## 🚦 Too many requests

Visitors may open a limited number of pages a minute; wait a minute, or log in. If visitors meet it without browsing much, the app is probably behind a proxy without `SLEEVE_SHELF_PROXIES=1`, so that they share one limit.

## 🙈 Covers or pictures are missing

Press **Sync** on the [Discogs sync](discogs.md#syncing-your-collection) screen and let the round end: its last step stores covers and pictures. Until then they come from Discogs and need a connection. An album not linked to a release has no cover from Discogs; see [Confirming matches](discogs.md#confirming-matches), or add a cover of your own on the album's page.

## 📷 A sleeve is not recognised

- **Take the photo again**: the whole front, straight on, in good light, out of a top-loader or plastic.
- **The album has no cover stored.** Sleeves are compared with the covers in your data folder, so [fetch those](#covers-or-pictures-are-missing) first.
- **The first photo takes long**, some 15 seconds for 1,200 covers: the app looks at every cover once.
- **"That is no photo that can be read."** The app reads JPEG, PNG and WebP of at most 16 MB. An ordinary camera JPEG may have 64 megapixels; a PNG or progressive JPEG 12.5, and a WebP 6. Use the camera rather than an edited picture.
- **Visitors** may send 20 photos a minute.

## 🫙 Shelves look too full

A shelf in **grey** is over its *estimated* width, which usually comes out too narrow: [measure it](how-to.md#measure-my-shelves). A shelf in **red** is over a width you measured. Then check the [album widths](widths.md#album-widths), box sets first.

## 🪹 A proposal leaves albums out

They found no room. Measure the shelves, or leave less room on each (*Room left on each shelf* under [Settings](settings.md#settings)). A shelf without a width, a showcase and a cabinet kept outside the sorting are not filled. A [location rule](sorting.md#location-rules) can be the cause too: what it binds to a cabinet goes there or nowhere, also when there is room in another.

## 🧊 I changed something and don't see it

After an update, restart the app: it reads its pages once, when it starts. Then reload the page in your browser.

## 📋 Still stuck?

Look at the log: the terminal the app runs in, or `docker logs sleeve-shelf`. Then [open an issue](https://github.com/mark-me/sleeve-shelf/issues) with what you did, what you expected and what happened. Leave out your Discogs token, your password, and the addresses of visitors in the log. A security problem is reported privately, as [SECURITY.md](https://github.com/mark-me/sleeve-shelf/blob/main/SECURITY.md) says.
