---
icon: lucide/flask-conical
---

# Development

## 🧑‍💻 Setting up

```sh
git clone https://github.com/mark-me/sleeve-shelf.git
cd sleeve-shelf
uv run python -m sleeve_shelf          # the app on http://127.0.0.1:5000
```

`uv` creates the environment from `pyproject.toml` on the first run. When trying something on real data, point the app at a **copy** of your data directory:

```sh
SLEEVE_SHELF_DATA_DIR=/tmp/data-copy SLEEVE_SHELF_PORT=5077 uv run python -m sleeve_shelf
```

The command line has a few more commands:

```sh
uv run python -m sleeve_shelf load <workbook.xlsx>
uv run python -m sleeve_shelf import-discogs <collection.csv>
uv run python -m sleeve_shelf enrich
uv run python -m sleeve_shelf set-picture "<artist>" <image>
uv run python -m sleeve_shelf set-cover <album id> <image>
```

!!! note "Screenshots of the user guide"
    The pictures in the user guide are taken from the running app by `docs-site/take_screenshots.py`, on a copy of a data directory, in English, each in the light and the dark theme, with covers and pictures of artists blurred ([D10](../project/decisions.md#d10)). A page shows both, `name.png#only-light` and `name-dark.png#only-dark`, and the site shows the one of its theme. Take them again after a screen changed:

    ```sh
    uv run --with playwright python -m playwright install chromium   # once
    uv run --with playwright python docs-site/take_screenshots.py data
    ```

!!! note "Templates are read at start-up"
    The running app does not pick up changed templates. Restart it after editing one — a frequent cause of "my change doesn't show".

## 🧪 Tests

```sh
uv run python -m pytest
```

The tests live in `tests/`. They use real files in `tmp_path` rather than mocks, and drive the web layer through Flask's test client. Each service has its own test file next to the web tests: `test_placing.py`, `test_storage.py`, `test_widths.py`, `test_taking_part.py`, and so on. A feature comes with its tests.

### The data of earlier releases

An update must lose nothing. `tests/upgrade/` holds, for every release from v0.11.0 on, a data directory made by that release's own code, and what the release said was in it (`expected.json`). `tests/test_upgrade.py` opens a copy of each with the code as it is now: everything is still there, every screen opens, and the owner can go on where they were.

When it fails, a change left the data of a release behind. Read the old form too (`renamed` in `persistence/store.py` does it for a field with a new name), or say under Update notes in the changelog what the owner has to do. Never make the data of a release again to get the test to pass.

The pull request that prepares a release adds the data of that release, made with the code about to be released, on a commit of its own branch:

```sh
uv run python tests/upgrade/make_data.py v1.0.0 HEAD
```

Commit the folder it makes. `tests/test_docs.py` fails as long as the newest release in the changelog has no such folder. Without `HEAD`, the script takes the code from the release's tag. What it does in the app is in the script itself: a feature that keeps something new in the data directory gets a step there, and a line in `describe.py`, which says what the data holds.

Every pull request runs these workflows; their checks are required to merge:

| Workflow | Checks |
| --- | --- |
| `tests.yml` | `lint` (ruff) and `tests` (pytest) |
| `docs.yml` | `docs`: `tests/test_docs.py` and the strict build of the site |
| `image-scan.yml` | `image-scan`: builds the image for amd64 and scans it with Trivy, publishing nothing |
| `security.yml` | `packages`, `workflows` (zizmor) and `secrets` (gitleaks); see [the vulnerability scan](deployment.md#vulnerability-scan) |
| `codeql.yml` | `analyze`: CodeQL for the Python code, the JavaScript in the templates and the workflows |

A pull request that changes only documentation (`docs-site/docs/`, `docs-site/zensical.toml`, the Markdown files at the top) skips `tests` and `image-scan`: the action `changed-paths`, shared with the other projects in [mark-me/.github](https://github.com/mark-me/.github/tree/main/actions), says so, and a skipped check counts as passed. The checks that ask it, `changes-tests` and `changes-image`, are required too, so nothing is skipped because one of them failed. `lint`, `docs` and the rest always run. [CONTRIBUTING.md](https://github.com/mark-me/sleeve-shelf/blob/main/CONTRIBUTING.md) says how a change is proposed.

## 🌐 Translations

All UI copy goes through Flask-Babel: `_()` and `ngettext()` in templates and views. After changing copy, extract the template again, update the catalogues, and fill in the Dutch for every new message in `src/sleeve_shelf/translations/nl/LC_MESSAGES/messages.po` — a test fails otherwise, also when a placeholder such as `%(num)d` is lost:

```sh
uv run python -m babel.messages.frontend extract -F babel.cfg --project "Sleeve & Shelf" \
  --copyright-holder "Mark Zwart" --no-wrap --sort-by-file --add-location=file \
  -o src/sleeve_shelf/translations/messages.pot .
uv run python -m babel.messages.frontend update -i src/sleeve_shelf/translations/messages.pot \
  -d src/sleeve_shelf/translations --no-wrap --no-fuzzy-matching --ignore-obsolete
```

There are two languages: English, the copy in the code, and Dutch. `web/language.py` picks the browser's language, unless one was chosen for the device under Settings (a cookie). Flask-Babel reads compiled catalogues (`.mo`, git-ignored); the app compiles any that are out of date when it starts, and the Docker build compiles them, as the container is read-only. Numbers are written as the language writes them: the template filter `decimal` for showing one ("39,8" in Dutch), `editable` for a form field (read back with a decimal comma or point). A message takes the formatted number as `%(width)s`, never `%(width).1f`. A label defined in Python outside a request (such as the menu in `web/navigation.py`) uses `lazy_gettext`, imported as `_` so the extractor finds it.

## 🧹 Code style

```sh
uv run python -m ruff check src tests
```

It checks for unused and undefined names, docstrings in the Google style, and functions that grow too complex.

Write code that reads like the code around it: plain names, short docstrings that say what something is for, comments only where the *why* is not obvious.

## 📖 This documentation

The site is built with [Zensical](https://zensical.org/) from `docs-site/`. Preview it while writing:

```sh
cd docs-site
uv run python -m zensical serve
```

and build it with `uv run python -m zensical build --strict`. `tests/test_docs.py` checks, among other things, that:

- every level-2 heading of the guides starts with an emoji, and no emoji is used twice across the site;
- the navigation names every page;
- every tab of the menu, environment variable, data file and service module is named in the guides;
- the newest release in the changelog has its data in `tests/upgrade/`.

Diagrams are written as Mermaid in a fenced block marked `mermaid`.

Every push to `main` publishes the site to GitHub Pages, through `.github/workflows/docs.yml`: it runs `tests/test_docs.py`, builds with `--strict`, and deploys. It can also be run by hand from the Actions tab.
