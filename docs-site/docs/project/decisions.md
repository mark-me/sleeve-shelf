---
icon: lucide/scale
---

# Decisions

The choices that shape Sleeve & Shelf, and why. Each says what it rules out: a change that does one of those things clashes with the decision. Such a change is not made quietly. Either it is dropped, or the decision is reconsidered first, here, with the reason it changed.

A decision that a test checks names the test. The others are checked when a change is reviewed.

## What the app is

### D1 · One owner, visitors look it up {#d1}

**Decided:** The app has one owner, who can change everything, and who logs in with one password. A visitor may look the collection up and nothing more: search and browse, read an album's and an artist's page, listen, and read the help. The app may be reached from the internet, so the login has to hold against strangers.

**Why:** It is one person's collection. Others may look at it, as they would at the cabinet itself.

**Rules out:** user accounts or roles; a visitor changing anything; a new screen open to visitors without being added to the list of what a visitor may open; relying on a private network to keep strangers out.

**Checked by:** `tests/test_access.py`, `test_a_visitor_may_look_the_collection_up_and_nothing_more`.

### D2 · Sorting follows the owner's layout {#d2}

**Decided:** The sorting follows the layout and the choices of the owner, whoever that is: their clusters, families, rules and the order on their shelves. A cluster is a group of artists the owner put together by sound, not a Discogs style. A rule has to make sense for any collection. When one is unclear, it is tried on real data, such as the example workbook and the collection the app was first made for; those show where a rule goes wrong, but are not the norm. No release waits for the state of one collection.

**Why:** Reasoning from first principles alone gave a rule (the workbook's own 20-year rule) that its layout contradicts, so rules are tried on real shelves. The decision first said that the sorting follows the workbook of one owner. That was reconsidered on 2026-12-23: the app is for any collection, and measuring one owner's shelves is not development.

**Rules out:** clusters made from Discogs styles; a sorting rule that is not tried on a real layout; a rule or a default figure that only suits one collection; a feature or release that waits for one owner to do something with their own shelves.

### D3 · Discogs data stays as Discogs has it {#d3}

**Decided:** Styles, genres, titles and names from Discogs are shown as Discogs has them, in either language.

**Why:** They are source data from outside, not the app's own words.

**Rules out:** translating Discogs data, or rewriting it to fit the app.

## How it treats the collection

### D4 · Nothing is moved or lost silently {#d4}

**Decided:** The app changes where a record stands only when the owner says so. A proposal sits next to the current layout until it is accepted. A later workbook upload changes only the layout. A shelf can only be removed when it is empty. Changing the layout by hand keeps a version to go back to. A cluster shift, a suggested location rule and an album gone from Discogs wait for the owner's decision.

**Why:** The app mirrors the real cabinets. A record only moves when someone moves it by hand, so the owner has to know about every move. A move they don't know about leaves the app and the shelves out of step, and a record is then looked for where it isn't.

**Rules out:** a proposal that replaces the layout by itself; a change to the layout without a version to go back to; removing a shelf that holds records; applying a suggestion without asking; removing an album because Discogs no longer lists it.

### D8 · A location rule binds, it does not reserve {#d8}

**Decided:** A location rule puts what it names in its cabinet and nowhere else. It does not reserve the cabinet: a proposal fills the room left there with the rest of the row, as in any other cabinet. A cabinet that should hold only what the owner put in it is kept outside the sorting instead. Decided by Mark on 2026-12-22 ([#115](https://github.com/mark-me/sleeve-shelf/issues/115)).

**Why:** A rule that reserved its cabinet emptied it of everything else. Dragging a cluster into another cabinet in the proposal, with its rule moving along, pushed the 42 albums that stood there on, and 37 ran off the last shelf.

**Rules out:** a rule that keeps everything else out of its cabinet.

## How it is built

### D5 · Files, not a database {#d5}

**Decided:** The collection is kept in plain JSON files in the data directory, one per kind of entity, read and written through DuckDB. There is no database file.

**Why:** The data stays readable and comparable by hand. At this scale (one owner, one collection, a handful of saved layouts) a database or a columnar format gains nothing.

**Rules out:** a database server or a `.duckdb` file; Parquet and Delta Lake; binary files for the collection.

### D6 · The app carries what it needs {#d6}

**Decided:** Bootstrap, SortableJS, Cytoscape.js, the menu icons and the letters are part of the app, and the help carries its own scripts and uses the system fonts. Covers and pictures are stored in the data directory once fetched.

**Why:** The app and its help work without an internet connection, and without depending on Discogs keeping its image addresses alive.

**Rules out:** scripts, styles, fonts or icons from a CDN; a page that does not work without its covers.

**Checked by:** `tests/test_docs.py`, `test_the_help_fetches_nothing_from_outside`, and `tests/test_security.py`, `test_the_app_carries_its_own_styles_and_letters`.

### D7 · Every page comes from the server {#d7}

**Decided:** The app can be installed on a phone's home screen, but has no service worker: every page comes from the server.

**Why:** The app shows the shelves as they stand now. A page kept on the phone could show a record on a shelf it has left since (see [D4](#d4)). At the cabinet the home network is there, so working offline adds nothing.

**Rules out:** a service worker; using the app offline on a phone.

### D9 · Images for releases and the test branch; `latest` is the newest release {#d9}

**Decided:** The Docker image is published for a release tag and for the `test` branch, not for a merge to `main`. A release `vX.Y.Z` gets the tags `X.Y.Z`, `X.Y`, from 1.0.0 on `X`, and `latest`; the `test` branch gets `test`. Every Monday the newest release is built again, with the security fixes of the base image, under `X.Y`, `X` and `latest`; `X.Y.Z` stays as it was released. A pull request that changes what the image is made from builds it without publishing it.

**Why:** Most people run `latest`, and should get a version that went through a release, with its changelog. Testing happens on `test`, so an image of `main` added nothing.

**Rules out:** `latest` pointing to anything but the newest release; publishing an image of `main`.

**Checked by:** `.github/workflows/docker-image.yml`.

### D10 · Discogs' data is kept; its images are the owner's {#d10}

**Decided:** What was fetched from Discogs, data and images, is kept in the data directory for good. The stored images are shown to the owner only: a visitor's browser gets them from Discogs itself.

**Why:** Fetching again takes hours at Discogs' rate limit, and the app has to work without a connection ([D6](#d6)). Discogs' API terms allow content to be kept for six hours only; for one owner's own use that is a small risk, taken knowingly. They also license images for personal use, so the app does not pass its copies on, and the guide's screenshots, which are public, show them blurred.

**Rules out:** throwing the Discogs cache away on a timer; serving a stored Discogs image to a visitor; a screenshot in the documentation with covers that can be recognised.

**Checked by:** `tests/test_covers.py`, `test_a_visitor_gets_images_from_discogs_and_no_stored_copy`.
