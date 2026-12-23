---
icon: lucide/layers
---

# Architecture

## 🏛️ Layers

```mermaid
flowchart TB
    web["<b>web/</b><br/>blueprints, templates, static"]
    insights["<b>insights/</b><br/>ties, network, statistics"]
    shelving["<b>shelving/</b><br/>storage, placing, moving, proposal,<br/>reorganising, spots, rules, showcase"]
    fetching["<b>fetching/</b><br/>Discogs sync and fetch,<br/>covers, recognition, listening"]
    library["<b>library/</b><br/>collection, artists, clusters,<br/>families, widths, versions"]
    sorting["<b>sorting/</b><br/>pure functions: eras, families,<br/>order, placement, spots, making room, reorganising"]
    ingestion["<b>ingestion/</b><br/>workbook, Discogs, Deezer,<br/>sleeves on a photo"]
    persistence["<b>persistence/</b><br/>JsonStore, Browse queries (DuckDB)"]
    domain["<b>domain/</b><br/>plain dataclasses"]

    web --> insights
    web --> shelving
    web --> fetching
    insights --> library
    shelving --> library
    fetching --> library
    library --> sorting
    library --> ingestion
    library --> persistence
    sorting --> domain
    ingestion --> domain
    persistence --> domain
```

| Path | What it holds |
| --- | --- |
| `src/sleeve_shelf/domain/` | Plain dataclasses, standard library only. No storage or web knowledge. |
| `src/sleeve_shelf/ingestion/` | Reading the outside world: the layout workbook (`initial_load`), the Discogs CSV export (`discogs_csv`) and API (`discogs_api`), the format-string parser (`formats`), Deezer (`deezer`), and recognising a sleeve on a photo with OpenCV (`cover_matching`). |
| `src/sleeve_shelf/sorting/` | The sorting engine: pure functions on domain objects, and the steps that carry a new layout out (`reorganising`). See [Sorting engine](sorting-engine.md). |
| `src/sleeve_shelf/persistence/` | `JsonStore` (one JSON file per entity) and the read queries for Browse. |
| `src/sleeve_shelf/library/` | The collection itself: `collection` (loading a layout, or starting empty), `artists`, `albums`, `clusters`, `alias_groups` (families), `widths`, `full_shelves` (the width figures from shelves that are full), `images` (pictures the user adds), `versions`, and `taking_part` (which albums are sorted). |
| `src/sleeve_shelf/shelving/` | Where albums stand: `storage` (cabinets and shelves), `placing` (moving by hand, location rules), `dragging` (the levels to drag at on Layout, and a drag in the proposal that moves the rest on), `moving` (the Move screen), `proposal`, `reorganising` (carrying a proposal out step by step), `at_a_glance` (all cabinets on Layout), `spots`, `making_room` (a full shelf passing albums on for a new one), `rule_suggestions`, `shifts`, `showcase`; and what screens show: `curation` (artists), `overview` (the Dashboard), `waiting` (what waits for the owner), `places` (shelves, rules and spots described). |
| `src/sleeve_shelf/fetching/` | What comes from outside: `discogs_import`, `enrichment`, `covers`, `recognition` (which album a photo shows), `listening`, and `overview` (the Discogs screen). |
| `src/sleeve_shelf/insights/` | What the collection tells: `ties` and `network` (no storage), `connections` (both from the collection as it stands), `collection_stats`. |
| `src/sleeve_shelf/*.py` | `config`, `access` and `cli` (the command line). |
| `src/sleeve_shelf/web/` | Flask blueprints, templates, static files; `web/app.py` builds the app. One blueprint per screen. |

`tests/test_architecture.py` checks these layers: `shelving`, `fetching` and `insights` may use `library`, but not each other, and `library` none of them.

A blueprint never writes to the store itself, and leaves gathering a screen's data to a service as well (`curation`, `fetching/overview`, `proposal_overview`, …): it reads and checks the form, calls a service, and turns the service's outcome into a page or a redirect. Business rules — *only an empty shelf can be removed*, *nothing drops off a shelf during a drag* — live in the services, where they have tests of their own.

!!! warning "A service and a blueprint can share a name"
    `shelving/storage.py` and `web/storage.py`, likewise `versions`. In web modules import names explicitly — `from sleeve_shelf.shelving.storage import save_shelf`.

## 🧵 A request, start to finish

Dragging a block on the Layout screen, as an example:

```mermaid
sequenceDiagram
    participant B as Browser (layout.js)
    participant W as web/layout.py
    participant P as shelving/placing.py
    participant V as library/versions.py
    participant S as JsonStore
    B->>W: POST /layout/move {shelf: [album ids]}
    W->>P: rearrange_shelves(store, contents, off_shelf)
    P->>S: load Placement, Album, Shelf
    alt an album would drop off a shelf
        P-->>W: ShelvesChanged
        W-->>B: 409 "reload the page"
    else
        P->>V: keep_restore_point
        P->>S: save Placement
        W->>S: shelf fill (DuckDB)
        W-->>B: 200 {how full each shelf now is}
    end
```

## 🔗 Changes that belong together

The files have no transactions, and the app serves several requests at once. Two things guard against half a change:

- **`store.together(EntityA, EntityB)`**: changes to several entities that stand or fall together go inside it. Should anything in the block fail, every file named is put back as it was. Other requests wait with writing until the block ends, so putting the files back never undoes what another saved. Only writing is held up: what a request loaded before a block and saves after it still overwrites what the block changed. The Move screen saves a move and the cluster it confirms this way.
- **The proposal is changed one request at a time.** Making, accepting or discarding a proposal, and starting a reorganisation from it, hold one lock (`placing.proposal_changes`). Adjusting it holds the same lock through `placing.proposal_edit`, which refuses with `ProposalGone` once the proposal is gone. New code that changes `ProposedPlacement` holds it too, from loading to saving. Hold the proposal **before** `together`, never within it, or two requests could wait for each other for good.

Both are locks in memory: the app runs as one process with several threads. A command run in a terminal beside the app does not wait for them.

## 🍔 The menu and its counts

The sections of the menu, in two blocks — looking things up, and managing the collection — and their tabs are declared once, in `web/navigation.py`; a new screen gets its tab there. Each section also has an icon, named after the section's key, in the sprite `web/static/vendor/menu-icons.svg`, which also holds those of Help, logging in and out, and the language at the end of the menu.

What waits for a decision — matches, family suggestions, albums without a place, shelves over a measured width — is counted in one place, `shelving/waiting.py`. The counts feed both the Dashboard and the numbers in the menu. Working them out takes a while (family suggestions compare every artist with every other), so they are kept until a data file or `config.yaml` changes.

Each tab also names the part of the user guide that explains its screen, as `help="user/shelves/#layout"`; pages that share a tab but have their own part are in `PAGE_HELP`. The **?** beside the tabs links there. The app serves the user guide itself under `/help/` (`web/help.py`): the Docker image builds it with `docs-site/build_help.py`, the user guide alone with the version at the foot of each page, and carries it in `/app/help`; a local run uses the whole site in `docs-site/site` once built, and GitHub Pages otherwise. `tests/test_help.py` checks that every page and anchor named exists — rename a heading in the guide and the test says which screen to update. A page it serves itself gets `static/help-theme.js` in its head, which hands the theme chosen in the app to the documentation theme.

Screens that need a collection are listed in `NEEDS_COLLECTION` in `src/sleeve_shelf/web/app.py`; without a collection they lead to the setup wizard.

## 🎨 Colours

The colours of both themes are custom properties at the top of `web/static/app.css`. Rules use those, never a colour of their own: `tests/test_colours.py` checks that each text can be read on what is behind it, with a contrast of at least 4.5 to 1. A new combination of text and background goes in its list `PAIRS`.

A cluster's colour comes from `web/cluster_colours.py`, for every screen. A template puts it in a style attribute with `cluster_style(cluster_id)`; `cluster_label` in `_cluster.html` makes a label of the name. The menu's colour is also in `web/pwa.py`, for the browser's bar and the installed app.

## 🛡️ Visitors and the owner

With a password set (`access.py`, kept hashed in `config.yaml`), `web/login.py` runs before every request. The owner — logged in, or anyone while there is no password — may do everything. A visitor may open only the endpoints in `VISITOR_PAGES`, and only with GET; what a visitor may send is the password, the language for the device, and a photo of a sleeve to recognise, which is never kept (`guard`). Any other page redirects to the login, any other POST gets a 403. A screen added later is therefore the owner's by default.

The pages a visitor may open hide their actions behind `{% if is_owner %}`, and the menu shows a visitor only Home, Browse / Search, Connections, Statistics (`navigation.visible_sections`) and Help. The session cookie is HTTPS-only (`SLEEVE_SHELF_HTTP_LOGIN=1` allows plain HTTP for a local try-out), signed with a key made once per installation (`data/session_key`), and holds the owner's login key (`owner_login_key` in `config.yaml`): random, made anew with every password and cleared with it, so changing the password logs out the other devices, and nothing in the cookie comes from the password. A password set before keys were kept gets one at the next login. Failed logins wait longer per address, and a visitor's listening, which asks Deezer on the app's behalf, is limited per address, as are the pages a visitor opens and the photos a visitor sends (20 a minute). The address is `request.remote_addr`: only with `SLEEVE_SHELF_PROXIES` set — the number of proxies before the app, 1 behind Tailscale Funnel — does Werkzeug's `ProxyFix` take it from `X-Forwarded-For`, from the entry the trusted proxy added. Without it a forwarded address is ignored, as a client could write a new one with every request. A login gets the key read together with the hash that was verified (`access.verified_key`), compared in constant time, and the session key is written whole or not at all. Going back to a page after logging in or choosing the language goes through `login.redirect_within`, which only follows a path of this app. A saved layout version is only ever a plain file name in `placements/` (`JsonStore._snapshot_path`).

## 🪜 Headers and other sites' forms

`web/security.py` adds to every response a Content-Security-Policy: a page runs only the app's own scripts and inline scripts carrying this request's nonce (`{{ csp_nonce() }}` in a template), with styles and letters of its own, and loads images, sound and video only from Discogs, Deezer and youtube-nocookie. Inline handlers such as `onchange="…"` do not run; `static/page.js` handles `data-submit-on-change` instead. Go to cabinet… on Layout is a form too: `layout.go` makes the address and redirects, so no script goes to an address it read from the page. Nothing may show the app in a frame. The help, being the documentation site, has a looser policy of its own.

A change — any request other than GET or HEAD — must come from a page of the app: `Sec-Fetch-Site` must be `same-origin`, or, from a browser too old to send it, `Origin` must be this host. A request with neither is not a browser's, so nobody can be tricked into sending it.

## 🖼️ Covers and pictures

Covers and artist pictures are hotlinked from Discogs until the fetch run has stored them in `data/covers/albums/` and `data/covers/artists/`. The template filter `local_cover` picks the stored copy when there is one. Every page has to work without them. Pictures a user adds are kept apart in `data/artist_pictures/`, with a small copy made by Pillow, and are never touched by a sync.
