---
icon: lucide/eye
---

# Visitors and the owner's login

| Release | Status | Issue | Related |
| ------- | ------ | ----- | ------- |
| [v0.6.1](../changelog.md#v061) | Released | — | [User guide](../../user/settings.md) |

## Why

Others may look the collection up, from anywhere, while only the owner changes it ([D1](../decisions.md#d1)).

## What you see

The [user guide](../../user/settings.md) describes it as its user meets it.

## Rules

- Single-user application: one owner, who can change everything. **Visitors** may look the collection up, nothing more (see below)
- **Visitors and the owner's login**. A visitor without a login can search and browse the collection, open an album's and an artist's page to read them, listen (Deezer previews, Discogs videos), and read the user guide. Everything else — every change, and every other screen — needs the owner's login:
  - **Closed unless listed**: one list in the app names what a visitor may open, and only to read (GET): Home and Statistics, Browse/Search, Connections, the album and artist pages, the previews, the help, covers and pictures the owner added, and the app's own files. Any other screen, and anything added later, asks for the login; a visitor's change is refused. What a visitor may send is the password, the language for the device, and a photo of a sleeve to recognise, which is never kept
  - **What a visitor sees**: the menu holds only the block for looking things up — Home, Browse / Search, Connections and Statistics — and Help; the album and artist pages leave out their actions (moving, location rules, width, own picture, *Put it there*, *Not this album*). Layout, Showcase, and the other screens are the owner's only
  - **Discogs' images come from Discogs**: a visitor's browser fetches covers and artist pictures from Discogs itself; the copies stored in the data directory are the owner's only, as Discogs licenses its images for personal use ([D10](../decisions.md#d10)). A cover or picture the owner added is shown to visitors too. In the network of Connections a visitor sees dots for artists without such a picture, as it can only draw images from the app
  - **Listening by a visitor is allowed**, though the first listen to an album keeps what Deezer found in `listening.json` — the only thing a visitor writes, and harmless
  - **The login**: a page asking for a password only, as there is one owner. The password is stored hashed; it is set with a command (`set-password`) and changed under Settings. Logged in, a device stays logged in until the owner logs out. After a few failed attempts each next attempt waits longer
  - **Without a password the app stays open**, everyone being the owner, as before; Settings says so. Setting a password is what makes visitors visitors
  - **Recovering**: a forgotten password is set again from the command line on the server (`set-password`, which can also `--remove` it); there is no reset by mail, as there is no mail
  - **Over plain HTTP** (a test on one's own machine or network) the HTTPS-only cookie would not be kept, so logging in would not stick: `SLEEVE_SHELF_HTTP_LOGIN=1` allows it there
  - The key that signs the session is made once per installation and kept in the data directory (`session_key`), so a login survives a restart or a new container. It is written whole or not at all, and one that is not a full key is made anew
  - A login is tied to exactly the password it was checked against, so a password changed during the login leaves it logged out; after logging in, only a page of this app is gone to (no other site, also not one written with a backslash). A login holds a random key made with each password (`owner_login_key`), not a hash derived from the password, which CodeQL marked as a weak hash of sensitive data; a password set before gets one at the next login, and a device logged in before logs in once more
  - **Checked by CodeQL**: every page that goes back to a page the request names — after logging in, choosing the language, confirming a cluster or a shift, pointing a style — only follows a path of this app; a saved layout version is only ever a plain file name in its folder; the names and titles the app compares are read in linear time, whatever their shape. CodeQL's default and security-extended Python suites and its default JavaScript suite find nothing
  - **What the browser may do**: every page tells the browser to run only the app's own scripts and to load images, sound and video only from Discogs, Deezer and YouTube without cookies (Content-Security-Policy), and that no other site may show it in a frame. A change has to come from a page of the app itself: one sent from another site — also another machine on the same domain — is refused
  - **Limits and the log**: a visitor opens at most 300 pages a minute per address — far more than anyone browsing by hand — and is then asked to wait a minute; at most 20 photos of a sleeve a minute, as each costs the server about half a second; files (covers, pictures, the help) are not counted, nor is the login page, which has its own limit, so the owner can always log in. The owner has no limit. Logins, failed logins and visitors held up are written to the log with the address, so guessing shows, and a tool such as fail2ban can act on it where the app is reached directly or behind one's own proxy
  - `config.yaml`, holding the Discogs token, the password's hash and the login key, is readable by the app's own user only; one written earlier with wider permissions is put right when the app starts
  - The Discogs token and all settings stay behind the login. The check against forms from other sites stays, and the session cookie is limited to this site
  - **Open to the internet** (through tsdproxy with funnel, once the owner's password is set): visitors reach the app publicly, not only over the owner's own network. So the login has to hold against strangers: the session cookie is sent over HTTPS only (the app sits behind HTTPS, as it already must to be installed on a phone), failed logins slow down per address — the address the trusted proxy names (`SLEEVE_SHELF_PROXIES`, the number of proxies before the app, 1 behind Tailscale Funnel); without that setting a forwarded address is not believed, as a client could make up a new one with every attempt — and the password should be a strong one, which the Settings screen says when it is set. A visitor's listening asks Deezer on the app's behalf; that is limited per visitor, so the app cannot be used to flood Deezer
