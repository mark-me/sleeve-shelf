"""Take the screenshots of the user guide from a running app, on a copy of a data directory.

Run from the repository, after installing the browser once:

    uv run --with playwright python -m playwright install chromium
    uv run --with playwright python docs-site/take_screenshots.py path/to/data

The data directory is copied first, so nothing in it changes; while the app changes it during the
copy, as a sync does, the copy is made again. The pictures land in
docs-site/docs/images/screens/, in English, each in the light and the dark theme (name.png and name-dark.png); only when every one of them
was taken, so a run that fails leaves the pictures there as they were. Covers and pictures of artists are blurred, as Discogs licenses its images for personal use only
and the guide is public. With --phone only the pictures of a phone are taken anew.
"""

import argparse
import io
import logging
import shutil
import sys
import tempfile
import threading
from pathlib import Path

from PIL import Image
from playwright.sync_api import Browser, Page, Route, sync_playwright
from werkzeug.serving import make_server

from sleeve_shelf.access import remove_password
from sleeve_shelf.config import load_settings
from sleeve_shelf.domain import Album, Artist
from sleeve_shelf.persistence import JsonStore
from sleeve_shelf.shelving.proposal import generate_proposal
from sleeve_shelf.shelving.reorganising import start
from sleeve_shelf.web.app import create_app

OUT = Path(__file__).parent / "docs" / "images" / "screens"
WIDTH, HEIGHT = 1280, 820
# A phone, for the screens that are used standing at the cabinets.
PHONE = {"width": 390, "height": 780}
# The app follows the device: what the name of a picture ends in, by the theme the device asks for.
THEMES = {"light": "", "dark": "-dark"}
# The album and artist the pages show: ones every collection of jazz has, or the first there is.
ALBUM_TITLE = "Kind Of Blue"
ARTIST_NAME = "Miles Davis"
# A blurred image keeps this many patches of colour a side: enough to see that it is a cover.
PATCHES = 6


def _first(items: list, wanted, fallback):
    return next((item for item in items if wanted(item)), fallback)


def _blurred(route: Route) -> None:
    """Every image that is not the app's own, blurred before the page gets it, the network's included."""
    request = route.request
    if request.resource_type != "image" or "/static/" in request.url or not request.url.startswith("http"):
        route.continue_()
        return
    with Image.open(io.BytesIO(route.fetch().body())) as image:
        size = image.size
        patches = image.convert("RGB").resize((PATCHES, PATCHES), Image.Resampling.BOX)
    out = io.BytesIO()
    patches.resize(size, Image.Resampling.BICUBIC).save(out, "PNG")
    route.fulfill(body=out.getvalue(), content_type="image/png")


def _open_both(browser: Browser, port: int, **device) -> dict[str, Page]:
    """A page in the light and one in the dark theme, by what the names of their pictures end in."""
    pages = {}
    for scheme, ending in THEMES.items():
        context = browser.new_context(
            base_url=f"http://127.0.0.1:{port}", locale="en-GB", color_scheme=scheme, **device
        )
        context.route("**/*", _blurred)
        # Layout's notice about saving put away, and Browse as the wall of covers.
        context.add_init_script(
            "try { localStorage.setItem('sleeve-shelf-layout-saved-notice', '1');"
            " localStorage.setItem('sleeve-shelf-browse-view', 'grid'); } catch (e) {}"
        )
        pages[ending] = context.new_page()
    return pages


def _shoot(
    pages: dict[str, Page], into: Path, address: str, name: str, *, ready: str | None = None, only: str | None = None
) -> None:
    """A screenshot in each theme: the window as it opens, or only the part of the page given.

    With ready, the page is first waited for until that element is there: a page that builds what
    it shows after loading says so.
    """
    for ending, page in pages.items():
        page.goto(address)
        if ready:
            page.wait_for_selector(ready, state="attached", timeout=60_000)
        # What is left to settle: covers and pictures coming in.
        page.wait_for_timeout(1500)
        path = into / f"{name}{ending}.png"
        if only:
            page.locator(only).screenshot(path=path)
        else:
            page.screenshot(path=path)
        print(f"{path.name}  {address}")


def _shoot_phone(browser: Browser, port: int, into: Path, copy: Path, artist: Artist) -> None:
    """The screens used at the cabinets, on a phone: the proposal and its reorganisation are made on the copy."""
    pages = _open_both(browser, port, viewport=PHONE, is_mobile=True, has_touch=True, device_scale_factor=2)
    store, settings = JsonStore(copy), load_settings(copy)
    _shoot(pages, into, "/storage/measure", "phone-measure")
    _shoot(pages, into, f"/move/?kind=artist&id={artist.id}", "phone-move")
    generate_proposal(store, settings.width_constants, settings.shelf_room_percent)
    _shoot(pages, into, "/proposal/", "phone-proposal")
    if not start(store, settings.width_constants):
        sys.exit("The reorganisation could not be started, so its picture cannot be taken.")
    _shoot(pages, into, "/reorganise/", "phone-reorganise")


# How often the copy is tried again when the app changed the data while it was being made.
COPY_ATTEMPTS = 3


def _signature(data: Path) -> tuple:
    """The collection's files as they are now: name, size and time of the last change."""
    files = [*data.glob("*.json"), *data.glob("config.yaml")]
    return tuple(sorted((path.name, path.stat().st_size, path.stat().st_mtime_ns) for path in files))


def _copy_at_rest(data: Path, copy: Path) -> None:
    """Copy the data directory, again when the app changed a file meanwhile.

    The app writes each file whole, but a sync changes several one after the other: a copy made
    in between would hold some files from before and some from after. The files are compared
    before and after copying, and the copy made anew while they differ.
    """
    for _attempt in range(COPY_ATTEMPTS):
        before = _signature(data)
        shutil.rmtree(copy, ignore_errors=True)
        # The artists' own pictures are left out of the copy: they are not needed to show the pages.
        shutil.copytree(data, copy, ignore=shutil.ignore_patterns("artist_pictures", "*.part"))
        if _signature(data) == before:
            return
    sys.exit(f"The data in {data} kept changing while it was copied; try again when the app is idle.")


def main() -> None:
    """Copy the data, run the app on the copy, and take each screenshot."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("data", type=Path, help="the data directory to copy")
    parser.add_argument("--phone", action="store_true", help="only the pictures of a phone")
    options = parser.parse_args()
    data = options.data
    if not (data / "albums.json").exists():
        sys.exit(f"No collection in {data}")
    OUT.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as temporary:
        copy = Path(temporary) / "data"
        taken = Path(temporary) / "screens"
        taken.mkdir()
        _copy_at_rest(data, copy)
        # The owner's screens are shown, without logging in.
        remove_password(copy)
        store = JsonStore(copy)
        albums, artists = store.load(Album), store.load(Artist)
        album = _first(albums, lambda a: a.title == ALBUM_TITLE, albums[0])
        artist = _first(artists, lambda a: a.name == ARTIST_NAME, artists[0])

        # The pages asked for are listed here, not each request.
        logging.getLogger("werkzeug").setLevel(logging.WARNING)
        # Port 0: whichever port is free, so a running app or another run is no obstacle.
        server = make_server("127.0.0.1", 0, create_app(copy))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch()
                if not options.phone:
                    pages = _open_both(browser, server.port, viewport={"width": WIDTH, "height": HEIGHT})
                    _shoot(pages, taken, "/", "home")
                    _shoot(pages, taken, "/dashboard/", "dashboard")
                    _shoot(pages, taken, "/browse", "browse")
                    _shoot(pages, taken, f"/albums/{album.id}", "album")
                    _shoot(
                        pages, taken, f"/connections/?artist={artist.id}", "connections",
                        ready="#ss-network[data-placed]", only="#ss-network-frame",
                    )
                    _shoot(pages, taken, "/layout/", "layout")
                    _shoot(pages, taken, "/unplaced/place", "place-all")
                # Last, as a proposal and a reorganisation show on the other screens too.
                _shoot_phone(browser, server.port, taken, copy, artist)
                browser.close()
        finally:
            server.shutdown()
        # All of them, or none: a run that stopped halfway changes nothing.
        for picture in taken.glob("*.png"):
            shutil.move(picture, OUT / picture.name)


if __name__ == "__main__":
    main()
