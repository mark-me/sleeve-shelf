<p align="center">
  <img src="assets/banner.png" alt="Sleeve & Shelf: organize your vinyl collection, shelf by shelf" width="100%">
</p>

*Digital housekeeping for an analog obsession.*

Sleeve & Shelf is a self-hosted web application that organizes a vinyl record collection across physical storage (cabinets and shelves), based on musical kinship, artist era, and available shelf space.

It's built for collectors who track their collection on [Discogs](https://www.discogs.com/) and want a sorting proposal they can review and fine-tune, rather than a rigid, fully automated system.

## Documentation

The documentation lives at **<https://mark-me.github.io/sleeve-shelf/>**:

- [User guide](https://mark-me.github.io/sleeve-shelf/user/) — getting started, the shortest ways through the app, browsing your shelves, Discogs, how the sorting works, [backup and updating](https://mark-me.github.io/sleeve-shelf/user/backup/), and troubleshooting
- [Developer guide](https://mark-me.github.io/sleeve-shelf/developer/) — architecture, data model, the sorting engine, development and deployment

## Status

Phases 1 to 3 are built, and Phase 4 (measuring and fine-tuning) has started.

- **Load and browse**: load a worked-out cabinet layout from an Excel workbook — or start without one — and browse or search the collection in physical shelf order, with album covers. Search also finds songs, once the tracklists are fetched from Discogs. **Connections** shows how the artists are tied together — band members, other names, families, who is on whose records, shared songs — as an interactive network. Covers and artist pictures are stored with your data, so they also show offline.
- **Find what to play, and where it goes back**: the app opens on Home, with a search and *Which one is this?* — take a photo of a sleeve and it says which album it is and where it goes back. Statistics shows who and what keeps coming back.
- **Discogs**: sync the collection straight from Discogs (or upload an export), and fetch styles, original release years and artist pictures. Albums that left your Discogs collection are reported; you keep or remove them yourself.
- **Organise and sort**: manage cabinets, shelves, clusters, artist families and location rules (the app suggests families from the artist names and from Discogs' members and aliases, and rules from the layout you already have), measure the shelves from your phone, see all cabinets at a glance, generate a sorting proposal, look at it and adjust it, and keep versions of the layout to go back to.
- **Reorganise**: carry a proposal out on the real shelves step by step, never with more records out than fit on your table, in rounds that end with an empty table.
- **Move**: one screen moves an album, an artist, a family or a whole cluster — to the front or the end of a shelf, right before or after an album, or to where it belongs, on your shelves or in a proposal — and shows which shelves change before anything moves.
- **New purchases**: an LP that stands on no shelf yet is suggested a spot in the layout as it is, and put there when you say so. When a purchase makes an artist's Discogs styles point to another cluster, the app says so and waits for you to move the artist or keep it where it is.
- **Showcase**: top-loaders that hold a sample of an artist's albums, exchanged one for one with the shelf.
- **On your phone**: the app can be installed to the home screen (over HTTPS) and opens on Home.
- **Visitors**: with an owner's password set, anyone else can search, browse, look at the connections and statistics, listen, and have a sleeve recognised, but only the owner, logged in, can change anything (`uv run python -m sleeve_shelf set-password`).

What each screen does is in the [functional design](https://mark-me.github.io/sleeve-shelf/project/features/), and what comes next on the [roadmap](https://mark-me.github.io/sleeve-shelf/project/roadmap/).

## Running it

Requires [uv](https://docs.astral.sh/uv/).

```sh
uv run python -m sleeve_shelf
```

Then open <http://127.0.0.1:5000> and upload your workbook (see `docs/import_example.xlsx` for the expected shape).

| Environment variable | Default | Purpose |
| --- | --- | --- |
| `SLEEVE_SHELF_DATA_DIR` | `data` | Where the collection is stored as JSON files |
| `SLEEVE_SHELF_HOST` | `127.0.0.1` | Set to `0.0.0.0` to reach the app from a phone on the same network |
| `SLEEVE_SHELF_PORT` | `5000` | Port to listen on |
| `SLEEVE_SHELF_HTTP_LOGIN` | — | Set to `1` to let the owner log in over plain HTTP (the login cookie is HTTPS-only otherwise) |
| `SLEEVE_SHELF_PROXIES` | — | Behind Tailscale Funnel or a reverse proxy: `1`, so each visitor is told apart by their own address |

If your browser can't upload the file (some managed machines block uploads), load it from the command line instead — the running app picks it up straight away:

```sh
uv run python -m sleeve_shelf load path/to/layout.xlsx
```

### Linking the collection to Discogs

Use the **Discogs** screen in the app: set your personal access token and press **Sync**. One round fetches your collection, takes it over, and fetches styles, years, tracklists, pictures and covers; what needs your decision is listed afterwards. You can also import your collection export instead. The same can be done from the command line — put the token in `config.yaml` inside the data directory (`discogs_token: ...`; the file is git-ignored), then:

```sh
uv run python -m sleeve_shelf import-discogs path/to/discogs-collection.csv
uv run python -m sleeve_shelf enrich
```

The first links the loaded albums to the releases in your Discogs export and adds vinyl that is new. The second fetches styles and original release years; it takes roughly a second and a half per lookup, and can be stopped and restarted without fetching anything twice.

### With Docker

```sh
docker run -d --name sleeve-shelf -p 127.0.0.1:5000:5000 -v sleeve-shelf-data:/data ghcr.io/mark-me/sleeve-shelf:latest
```

The collection is kept in the `/data` volume. Use the `:test` tag for the test branch, or a version such as `:1.0.0` for a specific release.

Two Compose examples are in [`docker/`](docker/): [`docker-compose.yml`](docker/docker-compose.yml) runs a pinned release on port 5000, and [`docker-compose.test.yml`](docker/docker-compose.test.yml) runs the latest build of the `test` branch on port 5001 with its own data volume, so a production and a test container can run side by side on one machine. To load a workbook from the command line inside the container:

```sh
docker cp layout.xlsx sleeve-shelf:/data/layout.xlsx
docker exec sleeve-shelf python -m sleeve_shelf load /data/layout.xlsx
docker exec sleeve-shelf rm /data/layout.xlsx
```

Run the tests with `uv run python -m pytest`.

## Tech stack

- **Backend**: Python, Flask (served by Waitress in the Docker image)
- **Frontend**: server-rendered templates with Bootstrap and vanilla JavaScript; drag-and-drop with SortableJS, the network with Cytoscape.js (all vendored, as are the fonts; no CDN)
- **Storage**: flat JSON files read and written through DuckDB (no database server) — single-user, self-hosted
- **Deployment**: Docker

## Roadmap (summary)

- **Phase 1 — MVP** (built): load an existing layout, browse and search it, link the collection to Discogs, configure cabinets and shelves, generate a sorting proposal (curated clusters, era bands by the decade an artist started, artist families), and adjust it by hand
- **Phase 2 — Ongoing use** (built): syncing with Discogs, album covers and artist pictures, a suggested spot for new purchases, a notice when a purchase would shift an artist's cluster, suggested families and location rules, and the showcase
- **Phase 3 — Refinement** (built): song search, a Dutch translation, one screen for moving, the network of connections, statistics, and a calmer proposal carried out a table full at a time
- **v0.12.0 — Seeing the whole** (released): dragging whole families and clusters in a proposal with all cabinets in view, location rules that no longer reserve their cabinet, and musicians with their picture in Connections
- **v0.13.0 — Calmer proposals** (released): a choice between a strict and a calm proposal, seeing which albums move, making room for a new record on a full shelf, and album widths worked out from a full shelf
- **v1.0.0 — Stable** (released): a test that the data of every release still opens, the documentation checked against the app, and its screenshots in the light and the dark theme

The [roadmap](https://mark-me.github.io/sleeve-shelf/project/roadmap/) has what comes next, the [changelog](https://mark-me.github.io/sleeve-shelf/project/changelog/) what each release brought, and the [ideas](https://mark-me.github.io/sleeve-shelf/project/ideas/) what is not planned yet.

## AI Transparency

AI tools, including Claude by Anthropic, were used during
the development of this project.

See [AI_DISCLOSURE.md](./AI_DISCLOSURE.md) for details.

## Discogs

This application uses Discogs' API but is not affiliated with, sponsored or endorsed by Discogs. 'Discogs' is a trademark of Zink Media, LLC. The app shows data provided by [Discogs](https://www.discogs.com/).

## License

Sleeve & Shelf is licensed under the [MIT License](LICENSE).
