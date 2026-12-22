"""Help: the user guide, served within the app under /help/.

The Docker image carries the user guide alone, built by docs-site/build_help.py, so the help
always belongs to the version that runs, and works offline. A local run uses the whole site
in docs-site/site once built, which holds the user guide too. Where neither is found, the help
is taken from GitHub Pages instead.
"""

from pathlib import Path

from flask import Blueprint, current_app, redirect, send_from_directory, url_for

blueprint = Blueprint("help", __name__, url_prefix="/help")

ONLINE = "https://mark-me.github.io/sleeve-shelf/"


def built_site() -> Path | None:
    """The folder of the built help, when there is one: it holds the user guide.

    Returns:
        The folder, or None.
    """
    directory = current_app.config.get("HELP_DIR")
    return directory if directory and (Path(directory) / "user" / "index.html").is_file() else None


@blueprint.get("/", defaults={"path": ""})
@blueprint.get("/<path:path>")
def page(path: str):
    """A page of the help: from the built site, or from GitHub Pages without one.

    Args:
        path: The page.
    """
    site = built_site()
    if path == "":
        # The help starts at the user guide: the image's help has no home page of the site.
        return redirect(url_for("help.page", path="user/"))
    if site is None:
        return redirect(ONLINE + path)
    if path.endswith("/"):
        path += "index.html"
    elif (site / path).is_dir():
        # A page is a folder with an index: its links are relative to the folder.
        return redirect(url_for("help.page", path=path + "/"))
    return send_from_directory(site, path)


def help_url(target: str | None) -> str:
    """The address of a part of the user guide.

    Args:
        target: The part as "page/#anchor"; None for the guide's start.

    Returns:
        The address.
    """
    page, _, anchor = (target or "user/").partition("#")
    return url_for("help.page", path=page) + (f"#{anchor}" if anchor else "")
