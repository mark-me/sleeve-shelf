"""Makes the data a release leaves behind, for the upgrade test (tests/test_upgrade.py).

    uv run python tests/upgrade/make_data.py v0.12.0        for a release that is tagged
    uv run python tests/upgrade/make_data.py v0.14.0 HEAD   in the pull request that prepares it

Checks the code out in a temporary worktree (the commit given, or else the release's tag) and runs
this file again with that code and its own locked packages. That run uses the app as its owner does,
through its screens, and writes what the data directory holds to tests/upgrade/<release>/: the data,
and what the release itself says is in it (expected.json). Commit the folder.

Every name in it is made up; nothing comes from anyone's collection.
"""

import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parent.parent
PASSWORD = "upgrade-test"
# Made anew by the app when missing: what signs a login has no place in a repository.
LEFT_OUT = ("session_key",)
PREVIEWS = ("/setup/upload",)

LAYOUT_HEADER = ["Locatie", "Vak", "Cluster", "Era-band (artiest)", "Jaar artiest", "Artiest", "Titel", "Formaat",
                 "Sorteerjaar (origineel)", "Jaarbron"]
FOUND = "origineel jaar (opgezocht)"
LAYOUT = [
    ["Kast", "a", "Jazz", "1950s", 1954, "Ada Vale", "Blue Lantern", "LP, Album", 1957, FOUND],
    ["Kast", "a", "Jazz", "1950s", 1954, "Ada Vale", "Late Tram", "LP, Album", 1955, FOUND],
    ["Kast", "a", "Jazz", "1950s", 1956, "Ada Vale Trio", "Three Corners", "LP, Album, Gat", 1959, FOUND],
    ["Kast", "a", "Jazz", "1960s", 1961, "Björn Ek", "Größe & Café", "LP, Album, 180", 1964, FOUND],
    ["Kast", "b", "Rock", "1970s", 1971, "The Paper Kites Club", "Second Post", "2xLP, Album", 1974, FOUND],
    ["Kast", "b", "Rock", "1970s", 1971, "The Paper Kites Club", "First Post", "LP, Album", 1972, FOUND],
    ["Kast", "b", "Rock", "1960s", 1966, "Marble Arcade", "Glass Stairs", "LP, Album", 1967, FOUND],
    ["Kast", "c", "Jazz", "1960s", 1961, "Björn Ek", "North Window", "LP, Album", 1962, FOUND],
    ["Kast", "c", "Rock", "1970s", 1971, "The Paper Kites Club", "The Whole Box", "5xLP, Comp + Box", 1999, FOUND],
    ["Koffer", "x", "Soul", "1970s", 1973, "Dora Finch", "Warm Side", "LP, Album", 1975, FOUND],
    ["Toplader", "front", "Rock", "1960s", 1966, "Marble Arcade", "Marble Arcade", "LP, Album", 1966, FOUND],
]
SHELVES = [["Kast", "a", 6, "1"], ["Kast", "b", 6, "2"], ["Kast", "c", 8, "3"], ["Koffer", "x", 10, "4"],
           ["Toplader", "front", 6, "5"]]
UNPLACED = [["Soul", "Dora Finch", "Cold Side"]]
# The export of a Discogs collection: an album the workbook has, one that looks like one, and a purchase.
EXPORT = (
    "Catalog#,Artist,Title,Label,Format,Rating,Released,release_id\n"
    'A1,Ada Vale,Blue Lantern,Nowhere,"LP, Album, RE",,1984,900001\n'
    'A2,Marble Arcade,Glass Stairs (Remastered),Nowhere,"LP, Album, RE",,2001,900002\n'
    'A3,Björn Ek,Evening Ferry,Nowhere,"LP, Album",,1966,900003\n'
)


def main(release: str, ref: str | None = None) -> None:
    """Run this file with the code of a release, checked out aside.

    Args:
        release: The release, such as v0.12.0.
        ref: The commit to take its code from; None for the release's tag.
    """
    if not re.fullmatch(r"v\d+\.\d+\.\d+", release):
        raise SystemExit(f"Not a release: {release}")
    with tempfile.TemporaryDirectory() as folder:
        code = Path(folder) / "code"
        _git("worktree", "add", "--quiet", "--detach", str(code), ref or release)
        try:
            environment = {k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV" and not k.startswith("SLEEVE_SHELF_")}
            done = subprocess.run(
                ["uv", "run", "--quiet", "--frozen", "python", str(Path(__file__).resolve()), "--here", str(HERE / release)],
                cwd=code,
                env={**environment, "PYTHONPATH": str(code / "src"), "PYTHONDONTWRITEBYTECODE": "1"},
                check=False,
            )
            if done.returncode:
                raise SystemExit(done.returncode)
        finally:
            _git("worktree", "remove", "--force", str(code))


def _git(*arguments: str) -> None:
    subprocess.run(["git", "-C", str(REPOSITORY), *arguments], check=True)


def make(target: Path) -> None:
    """Use the app as its owner does, and keep the data directory it leaves.

    Args:
        target: The folder of the release; what was there is replaced.
    """
    from describe import describe
    from sleeve_shelf.web.app import create_app

    with tempfile.TemporaryDirectory() as folder:
        data = Path(folder) / "data"
        # Over HTTPS, as the login's cookie asks for it.
        client = create_app(data).test_client()

        def post(address: str, **form) -> None:
            answer = client.post(address, data=form, base_url="https://localhost")
            # An upload shows what it would do; everything else leads on to a page.
            wanted = 200 if address in PREVIEWS else 302
            if answer.status_code != wanted or "error=" in answer.headers.get("Location", ""):
                raise SystemExit(f"{address}: {answer.status} {answer.headers.get('Location')}")

        _use(post, data)
        expected = describe(data)
        missing = [name for name, held in expected.items() if not held]
        if missing:
            raise SystemExit(f"Nothing was made of: {', '.join(missing)}")
        _keep(data, target, expected)


def _use(post, data: Path) -> None:
    """Everything the owner does, one screen after another."""
    from sleeve_shelf.domain import Album, Artist, Cabinet, Shelf
    from sleeve_shelf.persistence import JsonStore

    def the(entity: type, name: str) -> int:
        """The id of what has this name or title."""
        return next(i.id for i in JsonStore(data).load(entity) if getattr(i, "title", None) == name or getattr(i, "name", None) == name)

    post("/setup/upload", workbook=(_workbook(), "layout.xlsx"))
    post("/setup/confirm")
    post("/settings/", base_width_cm="0.6", surcharge_180_gram_cm="0.1", surcharge_gatefold_cm="0.25",
         showcase_fill_percent="70", shelf_room_percent="0", table_records="3")
    post("/discogs/import", export=(io.BytesIO(EXPORT.encode()), "collection.csv"))
    post("/discogs/import/confirm")

    # Cabinets and shelves: one measured, a showcase, and a cabinet kept outside the sorting.
    post(f"/storage/measure/{the(Shelf, 'a')}", width_cm="4.2")
    post(f"/storage/shelves/{the(Shelf, 'front')}", name="front", width_cm="4", type="top_loader", layer="", is_showcase="on")
    post(f"/storage/cabinets/{the(Cabinet, 'Koffer')}", name="Koffer", location="Attic", outside_sorting="on")
    post(f"/albums/{the(Album, 'The Whole Box')}/width", width_cm="3.4")

    # Families, rules, and the owner's own images.
    post(f"/families/suggestions/{the(Artist, 'Ada Vale')}/dismiss", source="name")
    post("/families/new", label="Arcade and Kites")
    for name in ("Marble Arcade", "The Paper Kites Club"):
        post("/families/1/members", artist=name)
    post("/rules/new", target_type="artist", target="Björn Ek", cabinet_id=str(the(Cabinet, "Kast")), note="Near the window")
    post(f"/artists/{the(Artist, 'Ada Vale')}/picture", picture=(_image("navy"), "ada.png"))
    post(f"/albums/{the(Album, 'Late Tram')}/cover", cover=(_image("orange"), "tram.png"))

    # A version, a reorganisation halfway, and a proposal that waits.
    post("/versions/save", label="As loaded")
    # From v0.13.0 on a proposal asks for its order; earlier releases pass it by.
    post("/proposal/generate", order="strict")
    post("/reorganise/start")
    post("/reorganise/step", step=_step(data))
    post("/proposal/generate", order="strict")
    # Last, as every screen asks for it from then on.
    post("/settings/password", new=PASSWORD, repeat=PASSWORD)


def _step(data: Path) -> str:
    """The step the Reorganise screen shows now."""
    from sleeve_shelf.web.app import create_app

    page = create_app(data).test_client().get("/reorganise/").text
    return re.search(r'name="step" value="([^"]+)"', page).group(1)


def _workbook() -> io.BytesIO:
    """The small workbook the collection is loaded from."""
    from openpyxl import Workbook

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Kastindeling"
    for row in [LAYOUT_HEADER, *LAYOUT]:
        sheet.append(row)
    for title, header, rows in (
        ("Vakoverzicht", ["Locatie", "Vak", "Capaciteit", "Toegankelijkheid"], SHELVES),
        ("Nog niet geplaatst", ["Cluster", "Artiest", "Titel"], UNPLACED),
    ):
        sheet = workbook.create_sheet(title)
        for row in [header, *rows]:
            sheet.append(row)
    content = io.BytesIO()
    workbook.save(content)
    content.seek(0)
    return content


def _image(colour: str) -> io.BytesIO:
    from PIL import Image

    content = io.BytesIO()
    Image.new("RGB", (24, 24), colour).save(content, "PNG")
    content.seek(0)
    return content


def _keep(data: Path, target: Path, expected: dict) -> None:
    """Put the data in the repository, without what signs the owner's login."""
    import yaml

    for name in LEFT_OUT:
        (data / name).unlink(missing_ok=True)
    settings = yaml.safe_load((data / "config.yaml").read_text(encoding="utf-8"))
    settings.pop("owner_login_key", None)
    (data / "config.yaml").write_text(yaml.safe_dump(settings, sort_keys=False), encoding="utf-8")
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree(data, target / "data")
    (target / "expected.json").write_text(json.dumps(expected, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--here"]:
        make(Path(sys.argv[2]))
    elif len(sys.argv) in (2, 3):
        main(*sys.argv[1:])
    else:
        raise SystemExit(__doc__)
