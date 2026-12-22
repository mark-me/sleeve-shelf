---
icon: lucide/rocket
---

# Getting started

## 🚀 Running the app

Sleeve & Shelf runs on your own machine or server and keeps everything in one data folder. With [uv](https://docs.astral.sh/uv/) installed:

```sh
uv run python -m sleeve_shelf
```

Then open <http://127.0.0.1:5000>. These environment variables change how it runs:

| Variable | Default | Purpose |
| --- | --- | --- |
| `SLEEVE_SHELF_DATA_DIR` | `data` | Where the collection is kept |
| `SLEEVE_SHELF_HOST` | `127.0.0.1` | Set to `0.0.0.0` to reach the app from your phone |
| `SLEEVE_SHELF_PORT` | `5000` | The port to listen on |
| `SLEEVE_SHELF_HTTP_LOGIN` | — | Set to `1` to log in over plain HTTP. The login is kept for HTTPS only otherwise, so without it a password you set over `http://` cannot be used from your phone |
| `SLEEVE_SHELF_PROXIES` | — | Behind Tailscale Funnel or a reverse proxy: `1` |

!!! warning "Set a password before others can reach the app"
    Without a password, anyone who can reach the app can change everything. That is fine on `127.0.0.1`; before you set `SLEEVE_SHELF_HOST` to `0.0.0.0`, or open the app to the internet, [set a password](settings.md#visitors-and-your-password).

!!! note "Restart after an update"
    The app reads its page templates once, when it starts. After updating, restart it to see the changes.

## 🐳 With Docker

```sh
docker run -d --name sleeve-shelf -p 127.0.0.1:5000:5000 \
  -v sleeve-shelf-data:/data ghcr.io/mark-me/sleeve-shelf:latest
```

Then open <http://127.0.0.1:5000>. The `127.0.0.1:` keeps the app to this machine: Docker opens a published port past the firewall, so `-p 5000:5000` would put it before your whole network. To reach it from your phone, put a proxy with HTTPS on the same machine before it, and [set a password](settings.md#visitors-and-your-password) first. In the container that is `docker exec -it sleeve-shelf python -m sleeve_shelf set-password`.

Your collection lives in the `/data` volume, so it survives updates of the container. Compose examples are in the `docker/` folder of the repository. [Backup and updating](backup.md) says how to keep it safe.

## 🌱 First start

On the first visit the app offers two ways in. Until one is taken, the menu holds only **Help**, which opens at this part of the guide, and the other language.

**You already worked out a layout.** Upload the Excel workbook in which you keep your cabinet layout (`docs/import_example.xlsx` in the repository shows the expected shape). The app reads your cabinets, shelves, clusters and albums from it, shows a preview, and opens on Browse / Search once you confirm. Nothing else needs to be set up.

**You start from your Discogs collection.** Without a workbook you enter your cabinets and shelves yourself, bring in your collection from Discogs, and let the app propose a layout. The Dashboard lists the steps in order.

Loading a workbook again later — **Import workbook** on the Discogs screen — changes only where your albums stand. Its preview first names the albums that would lose their place, with where each stands now, and the albums that would be added.

!!! tip "When the browser can't upload"
    Some managed computers block file uploads in the browser. Load the workbook from the command line instead; the running app picks it up straight away:

    ```sh
    uv run python -m sleeve_shelf load path/to/layout.xlsx
    ```

    Loaded over a collection, it names afterwards what the preview would have: the albums that lost their place, with where each stood, and the albums that were added.

## 📱 On your phone

The app is made to be used in front of your cabinet. On a phone the menu folds away behind the ☰ button, and Browse / Search shows one shelf at a time with *Previous shelf* and *Next shelf* at the bottom.

You can install it on your home screen like an app. Browsers only offer that over **HTTPS** (or on `localhost`), so put the app behind something that provides HTTPS — Tailscale, or a reverse proxy. Installed, it opens on Home, without the browser's address bar.
