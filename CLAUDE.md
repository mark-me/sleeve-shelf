# Sleeve & Shelf

A self-hosted, single-user Flask app that organizes a vinyl collection across cabinets and shelves. It loads an existing layout from a spreadsheet, lets the owner browse and search it in physical shelf order, links the albums to Discogs, and proposes a sorted layout that can be adjusted by hand.

The owner, Mark, writes in Dutch; reply in Dutch. Code, comments, UI copy and the documentation are in English.

Follows the playbook, version 2.10 ([PLAYBOOK.md](https://github.com/mark-me/.github/blob/main/PLAYBOOK.md)). Read it before you change anything: it holds the docs, the roadmap and functional design, the known issues and decisions, the issues and the project board, and how to work here. What follows is particular to this repository.

## Where things stand

- Main branch: `main`. Project board: [Sleeve & Shelf](https://github.com/users/mark-me/projects/4).
- Branches that stay: `main` and `test` (its push builds the `test` image). Others go once merged, as the playbook says.
- What the app does, screen by screen, is the functional design: [docs-site/docs/project/features/](docs-site/docs/project/features/), one page per feature, Released or Planned. Read the page before changing behaviour.
- The choices that shape the app are in [docs-site/docs/project/decisions.md](docs-site/docs/project/decisions.md); what comes next is on the [roadmap](docs-site/docs/project/roadmap.md) (no release planned yet); problems and choices waiting for Mark are on [known-issues.md](docs-site/docs/project/known-issues.md).
- The entities and their fields are in [docs-site/docs/developer/data-model.md](docs-site/docs/developer/data-model.md).

## Commands

```sh
uv run python -m sleeve_shelf                      # run the app on http://127.0.0.1:5000
uv run python -m pytest                            # run the tests
uv run python -m ruff check src tests              # unused and undefined names, docstrings, and complexity
uv run python -m sleeve_shelf load <workbook.xlsx> # load a layout workbook
uv run python -m sleeve_shelf import-discogs <collection.csv>
uv run python -m sleeve_shelf enrich               # fetch styles and original years from Discogs
uv run python -m sleeve_shelf set-picture "<artist>" <image>  # add your own picture of an artist
uv run python -m sleeve_shelf set-cover <album id> <image>    # add your own cover of an album
uv run python -m sleeve_shelf set-password         # the owner's password (also to recover it); --remove opens the app
```

After changing UI copy, extract the translation template again, bring the catalogues up to date, and fill in the Dutch for every new or changed `msgid` in `translations/nl/LC_MESSAGES/messages.po` (a test fails otherwise):

```sh
uv run python -m babel.messages.frontend extract -F babel.cfg --project "Sleeve & Shelf" --copyright-holder "Mark Zwart" --no-wrap --sort-by-file --add-location=file -o src/sleeve_shelf/translations/messages.pot .
uv run python -m babel.messages.frontend update -i src/sleeve_shelf/translations/messages.pot -d src/sleeve_shelf/translations --no-wrap --no-fuzzy-matching --ignore-obsolete
```

The documentation site (Zensical, in `docs-site/`) has a user guide and a developer guide:

```sh
cd docs-site && uv run python -m zensical serve           # preview while writing
cd docs-site && uv run python -m zensical build --strict  # build; warnings fail it
```

The user guide's screenshots are taken by `docs-site/take_screenshots.py` from a copy of a data directory (`uv run --with playwright python docs-site/take_screenshots.py data`); take them again when a screen they show changes. Each is taken in the light and the dark theme (`name.png`, `name-dark.png`), and a page shows both, with `#only-light` and `#only-dark` behind the address. Every level-2 heading of the guides starts with an emoji, unique across the site (the project pages under `project/` have none, except the changelog, which follows the playbook's format: 🚧 Unreleased, then `## 📦 vX.Y.Z {#vxyz}` per release with its date, and under it ⚠️ Update notes, ✨ Added, 🔄 Changed, 🩹 Fixed, 🔒 Security, 🗑️ Removed; a feature page links its release as `changelog.md#vxyz`); Every page but the home page starts with an icon of the Lucide set that comes with the theme, for the navigation on the left (`---`, `icon: lucide/history`, `---`; a guide's page and the feature page on the same subject share one). `tests/test_docs.py` checks the emoji, the icons, that the navigation in `zensical.toml` names every page, and that the guides name every tab, environment variable, data file and service module (see there when adding one). Mermaid's ER diagrams treat some words as keywords (`Style`): quote such an entity name, as the data model does. A push to `main` publishes the docs to GitHub Pages (`.github/workflows/docs.yml`). The app serves the user guide as its help under `/help/` (`web/help.py`): the Docker image builds it alone with `docs-site/build_help.py` (`uv run python build_help.py --strict --version <v> <dir>` from `docs-site`), with the version at the foot of each page, and carries it (`SLEEVE_SHELF_HELP_DIR`); a local run uses `docs-site/site` once built, else GitHub Pages. Each tab in `web/navigation.py` names its part of the user guide (`help="user/shelves/#layout"`); `tests/test_help.py` checks every such page and anchor exists, so renaming a heading in the guide means updating it there.

Always use the `python -m` form. On Mark's managed work laptop the generated `.exe` console scripts (`uv run pytest`, `uv run sleeve-shelf`) are refused; the module form works everywhere.

Environment variables: `SLEEVE_SHELF_DATA_DIR` (default `data`), `SLEEVE_SHELF_HOST`, `SLEEVE_SHELF_PORT`, `SLEEVE_SHELF_HTTP_LOGIN=1` to let the owner log in over plain HTTP when trying things locally (the session cookie is HTTPS-only otherwise), and `SLEEVE_SHELF_PROXIES` — the number of proxies before the app that may say who a visitor is (1 behind Tailscale Funnel; without it a forwarded address is ignored, so all visitors behind a proxy would share one limit).

## Layout of the code

Strict separation of concerns; keep it that way. `tests/test_architecture.py` checks which layer may import which: `library` uses nothing of `shelving`, `fetching` or `insights`, and those three nothing of each other. It also checks that only `web/` knows Flask, and that a view stays thin: it reads the form and shows a page, and a service gathers what the page needs (returned as a dict of what the template uses; building a URL stays in the view).

| Path | What it holds |
| --- | --- |
| `src/sleeve_shelf/domain/` | Plain dataclasses, standard library only. No storage or web knowledge. |
| `src/sleeve_shelf/ingestion/` | Reading the outside world: the layout workbook, the Discogs CSV export, the Discogs API (collection, release, master and artist), the format-string parser, and `cover_matching` (recognising a sleeve on a photo, with OpenCV). |
| `src/sleeve_shelf/sorting/` | The sorting engine: pure functions on domain objects (era bands, families, order, placement, and `reorganising`: the rounds of steps that carry a new layout out). |
| `src/sleeve_shelf/persistence/` | `JsonStore` (one JSON file per entity, read and written through DuckDB) and the read queries for Browse. |
| `src/sleeve_shelf/library/` | The collection itself: `collection` (loading a layout, or starting empty), `artists`, `clusters`, `alias_groups`, `widths` (album widths, estimated or measured), `full_shelves` (the width figures worked out from measured shelves that are full), `versions`, `taking_part` (which albums are sorted and which shelves a proposal fills), `albums` (what an album's page shows). |
| `src/sleeve_shelf/shelving/` | Where albums stand: `storage` (cabinets and shelves: adding, changing, ordering, and removing only what is empty), `placing` (moving albums by hand by dragging on Layout, with the check that nothing drops off a shelf, and setting the location rules and finding the ones that bind an album or artist), `dragging` (the levels to drag at on Layout, and a drag in the proposal: the block put in and the rest moved on along all cabinets, a location rule moved along, and Undo), `moving` (the Move screen: an album, artist, family or cluster to a shelf or to where it belongs, as a plan to look at before it is carried out), `proposal`, `reorganising` (carrying a proposal out step by step), `spots` (a suggested spot for a new purchase), `making_room` (a full shelf passing a few albums on so the purchase fits), `rule_suggestions`, `shifts` (a purchase that points an artist to another cluster), `showcase`, `curation` (the Artists list and an artist's page), `overview` (the Dashboard's figures), `waiting` (what waits for the owner), `places` (shelves to choose from, rules and spots described). |
| `src/sleeve_shelf/fetching/` | What comes from outside: `discogs_import` (a sync or an uploaded export, matches, albums that left Discogs), `enrichment` (fetching from Discogs and applying it), `covers` (images kept in the data directory), `recognition` (which album a photo of a sleeve shows; the features of the covers kept in `covers/recognition.npz`), `listening`, `overview` (what the Discogs screen says). |
| `src/sleeve_shelf/insights/` | What the collection tells: `ties` (the kinds of tie and what Discogs lists, no storage), `network` (the network and the way between two artists, no storage), `connections` (both from the collection as it stands), `collection_stats` (the figures on an artist's and an album's page and the Statistics screen). |
| `src/sleeve_shelf/*.py` | `config`, `access` (the owner's password), `cli` (the command line). The package's own `__init__.py` imports nothing, so a service never loads Flask. |
| `src/sleeve_shelf/web/` | Flask blueprints, templates, static files; `web/app.py` builds the app (`create_app`). One blueprint per screen. The menu's sections — in two blocks, looking things up and managing the collection — and their tabs are declared in `web/navigation.py`; a new screen gets its tab there. |
| `src/sleeve_shelf/web/pwa.py`, `web/static/icons/` | The web app manifest and the icons for installing the app on a phone. No service worker, on purpose. |
| `docker/` | The workflows that run on a pull request are listed in [developer/development.md](docs-site/docs/developer/development.md). Dockerfile and Compose examples; `.github/workflows/docker-image.yml` builds and publishes the image, after `.github/workflows/security.yml` has checked the runtime packages (`uv export --no-dev`) for HIGH and CRITICAL vulnerabilities with a fix. The workflow also scans the built image before pushing it (the shared action `install-trivy` of `mark-me/.github` installs Trivy for both). Trivy runs in an empty folder so no `.trivyignore` or `trivy.yaml` from a pull request is read; keep it that way. All stages of the Dockerfile use the same `python:` image (the virtual environment works only with the Python it was made for); a new Python version is moved by hand there and in `.python-version` together. The Compose examples run the container read-only (only `/data` and `/tmp` writable): anything new the app writes belongs in the data directory. |

Docstrings follow the Google style: packages, modules, classes (fields under `Attributes:`) and public functions (`Args:`, `Returns:`, `Raises:`). A view gets a line saying what it shows, with `Args:` for what its route takes; a private function only when it does not speak for itself; a function inside a function and a test none. `ruff` and `tests/test_architecture.py` check this. The Reference pages of the developer guide are generated from them (`domain`, `sorting`, `persistence`, `insights.ties`, `insights.network`, by mkdocstrings).

Things that are easy to get wrong:

- **Adding a field to an entity** means three places: the dataclass in `domain/`, its column list in `persistence/store.py` (`_TABLES`), and the data model in `docs-site/docs/developer/data-model.md` (the field list and the Mermaid diagram).
- **A service module and a blueprint can share a name** (`library/versions.py` and `web/versions.py`, `shelving/storage.py` likewise). In web modules import names explicitly — `from sleeve_shelf.library.versions import save_version`.
- **`JsonStore.save` rewrites the whole file.** Load the list, change it, save the list. The files have no transactions: changes to several entities that belong together go inside `with store.together(EntityA, EntityB):`, which puts every file back as it was should anything in the block fail (a move with the cluster it confirms, for one), and other requests wait with writing until it ends. Hold the proposal before it, never within (a deadlock).
- **The proposal is changed one request at a time** (`shelving.placing.proposal_changes` and `proposal_edit`, one lock in memory, as the app is one process with several threads): making, accepting or discarding a proposal holds it, and so does adjusting it, which `proposal_edit` refuses with `ProposalGone` once the proposal is gone. Something new that changes `ProposedPlacement` holds it too, from loading to saving.
- **`store.remembered(key, work)`** keeps what takes long to work out (the network, the suggested spots, what waits for the owner) until a data file or the settings change. The answer is shared, so it is never changed, and it is not for what is loaded in order to be saved again.
- **A new id comes from `store.next_id(Entity, items)`**, never from "highest + 1": ids of removed items stay taken, because saved versions and location rules still name them.
- **Queries read several entity files at once** and fail when one doesn't exist yet. Check `store.exists(...)` or `has_collection()` first.
- **Visitors and the owner** (`web/login.py`): with a password set, a visitor may open only the endpoints in `VISITOR_PAGES`, and only with GET — besides the password, the language and a photo of a sleeve to recognise (`guard`), each POST a visitor may send; everything else asks for the login. A new screen is therefore the owner's by default. A page a visitor may open hides its actions behind `{% if is_owner %}` — check what a visitor sees when adding a button to Browse, an album's or an artist's page. Without a password everyone is the owner, so the tests that don't set one are unaffected.
- **The Content-Security-Policy** (`web/security.py`) runs no inline handler (`onchange="…"`) and no inline script without the request's nonce: give a `<script>` in a template `nonce="{{ csp_nonce() }}"`, and put behaviour in a static file. A new outside source — an image host, an audio CDN — has to be added to the policy, or the browser refuses it without a word. A page compared whole in a test differs in its nonce on every request.
- **Visitors are limited per address** (`web/login.py`): pages a minute, listens, and failed logins. A new endpoint that serves only a file (an image, a static asset) belongs in `_NOT_COUNTED`, or a shelf of covers counts against the limit.
- **A screen that needs a collection** is listed in `NEEDS_COLLECTION` in `src/sleeve_shelf/web/app.py`; without a collection it then leads to the wizard. Don't add a guard of its own to the blueprint.
- **UI copy goes through Flask-Babel**: `_()` and `ngettext()` in templates and views. The catalogues are in `src/sleeve_shelf/translations/` (template `messages.pot`, English `en/`, Dutch `nl/`). The language is the browser's, or the one chosen for the device under Settings (`web/language.py`, a cookie). Every message needs its Dutch, with the same placeholders; use Mark's own terms: kast, vak, indeling, cluster, era-band, toplader, uitstalling (showcase). Compiled `.mo` files are git-ignored: the app compiles them at start when the `.po` is newer, and the Docker build compiles them (the container is read-only). Discogs data (styles, titles) is never translated. A decimal number on a page goes through the `decimal` filter ("39,8" in Dutch), one in a form field through `editable`; never `'%.1f' | format(...)` or `%(width).1f` in a message, which always write a point. Layout's script writes them with `toLocaleString`. A visitor may choose the language too (the menu), a POST a visitor may send.
- **Bootstrap, SortableJS, Cytoscape.js and the menu icons are vendored** in `web/static/vendor/` so the app works offline. The icons are Bootstrap Icons 1.11.3 in one sprite, `menu-icons.svg`: one per section, named after its key in `web/navigation.py`, and `help`, `login`, `logout` and `language` for the links at the end of the menu. Don't switch them to a CDN. The help is offline too: Mermaid and GLightbox are carried in `docs-site/docs/javascripts/vendor/` and the theme uses the system fonts (`tests/test_docs.py` checks it), so the help's policy allows nothing from outside. Cytoscape adds a `<style>` of its own unless an element with the id `__________cytoscape_stylesheet` exists, which the policy would refuse: the Connections page links `connections.css` under that id. Covers and pictures are shown from `data/covers/albums/` and `data/covers/artists/` once the fetch run has stored them (template filter `local_cover`), and from Discogs until then, and always from Discogs for a visitor (D10); every page has to work without them.

## Data

The `data/` directory is git-ignored. It holds the collection as JSON files, the Discogs cache, saved layout versions in `placements/`, stored covers and pictures in `covers/albums/` and `covers/artists/`, pictures of artists Mark added himself in `artist_pictures/` (his own: never delete or overwrite them; the `.thumb.jpg` files next to them are small copies made with Pillow), covers of albums he added himself in `album_covers/` (his own too), `covers/recognition.npz` (the features of the covers for recognising a sleeve; worked out again when removed), `session_key` (signs the owner's login; made once), and `config.yaml` — which contains the Discogs token and the owner's password, hashed. Never commit it, and never print the token in full; the UI shows only its last four characters.

The Discogs cache (`discogs_releases.json`, `discogs_masters.json`, `discogs_artists.json`, `discogs_musicians.json`) took hours to fetch at Discogs' rate limit. Don't delete it, and don't start an enrichment while another is running.

When trying something out on real data, work on a copy of `data/` (point `SLEEVE_SHELF_DATA_DIR` at it), not on `data/` itself. `docs/import_example.xlsx` is Mark's own layout workbook and the reference for the workbook format.

## How we work

- **The docs move with the code.** Every change in behaviour is reflected in the same piece of work: the feature page's rules, the user guide where a screen changes, the data model if entities changed, and the changelog under Unreleased.
- **Decisions are Mark's.** When a feature page leaves something open, say what the options are and recommend one, and record his decision on the page (and on `decisions.md` when it lasts). A choice made without asking is reported as such and goes on `known-issues.md` as a **Decision**, with its issue, until Mark has looked at it.
- **Sorting follows the owner's layout, whoever that is** ([D2](docs-site/docs/project/decisions.md#d2)): a rule has to make sense for any collection. When one is unclear, try it on `docs/import_example.xlsx` and the loaded collection; they are a test case, not the norm, and nothing waits for Mark to measure or arrange his own shelves. **Nothing is moved or lost silently** ([D4](docs-site/docs/project/decisions.md#d4)): keep new features in that spirit.
- **A release comes with its data** for the upgrade test (`tests/upgrade/`): the pull request that prepares it adds the folder `uv run python tests/upgrade/make_data.py vX.Y.Z HEAD` makes. When that test fails, fix the reading of old data; never make a release's data again to get it to pass. See [developer/development.md](docs-site/docs/developer/development.md).
- **The review before a release** looks at `src/sleeve_shelf`. The layers above and `tests/test_architecture.py` say what each part may use, so the review looks for what the test does not see: a rule that is in more than one place, and a rule in a view or a template. A mistake costs the most in `persistence/`, and where pictures and covers the owner added are kept: run all tests after a change there, with the upgrade test.
- **Tests accompany every feature.** They live in `tests/`, use real files in `tmp_path`, and drive the web layer through Flask's test client.
- **Say what was and wasn't verified.** Report which screens were actually looked at and which are covered by tests only. Screenshots can be taken with headless Chrome against a server on a spare port; interactions such as dragging have not been exercised in a real browser.
- **Mark commits himself**, on a feature branch. Commit messages are always in **English**, even though the conversation is in Dutch: a short subject line, and a body when the change needs explaining. Don't commit or push unless asked.

## Known and accepted

- Browser file uploads fail on Mark's work laptop because of a local policy. That is accepted; the `load` and `import-discogs` commands are the way around it. Don't investigate it or list it as a problem.
- Shelf widths loaded from the workbook are estimates (LP-units × base width) and come out too narrow, so shelves show as overfull until measured. That is expected, not a bug.
- The Docker image builds on GitHub from the `test` and `main` branches; there is no Docker on the work laptop.
