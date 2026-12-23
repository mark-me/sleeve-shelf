---
icon: lucide/list-checks
---

# I want to…

The shortest way through the app for what you do most. Each step links to the part of this guide that explains the screen.

## 🛍️ Put a new record away

1. Add the record to your collection on Discogs, then press **Sync** on the [Discogs sync](discogs.md#syncing-your-collection) screen.
2. Open **Worklist → Unplaced**. The new record carries a **New** label, with the shelf the app suggests and the two albums it goes between.
3. Stand it there on your real shelf, and press **Put it there**.

Is the artist new to your collection? Then the spot follows its Discogs styles and may be off: **Other spots** and **Somewhere else…** offer [other places](worklist.md#albums-without-a-place). Is the shelf full? [**Make room…**](worklist.md#making-room-on-a-full-shelf) shows which few albums to pass on to the next shelf. With several records, **Place all at once…** shows them together.

## 🔙 Put a record back

1. On **Home**, press **Which one is this?** and take a photo of the front of the sleeve.
2. The app says which cabinet and shelf it goes back to, and between which two albums.

Without a camera: type the artist or title in the search field on Home. The place beside the album opens its shelf with the album marked. When a photo isn't recognised, see [A sleeve is not recognised](troubleshooting.md#a-sleeve-is-not-recognised).

## 🪡 Measure my shelves

![Measure shelves on a phone: a width for each shelf, in walking order](../images/screens/phone-measure.png#only-light){ width="300" }
![Measure shelves on a phone: a width for each shelf, in walking order](../images/screens/phone-measure-dark.png#only-dark){ width="300" }

1. Stand at your cabinets with your phone and a tape measure, and open **Shelves → Cabinets → Measure shelves**.
2. Type each shelf's **inside width** in cm and press Enter; the next shelf is ready. You can stop at any time.
3. Measured what you wanted? **Make a new proposal** uses the new widths.

[Widths and measuring](widths.md) says why this matters.

## 🎻 Move an artist or a whole cluster

![Move on a phone: what goes, and where to](../images/screens/phone-move.png#only-light){ width="300" }
![Move on a phone: what goes, and where to](../images/screens/phone-move-dark.png#only-dark){ width="300" }

1. Press **Move…** on the page of an album, artist or cluster, or open **Shelves → Move** and search for it.
2. Choose where to: where it belongs, the front or the end of a shelf, or right before or after an album.
3. Look at what changes on every shelf. Only then press **Move**; the layout from before is kept.

[Move](shelves.md#move) explains each choice.

## 🚧 Carry out a new layout

![The proposal on a phone: look at it, adjust it, carry it out](../images/screens/phone-proposal.png#only-light){ width="300" }
![The proposal on a phone: look at it, adjust it, carry it out](../images/screens/phone-proposal-dark.png#only-dark){ width="300" }
![Reorganise on a phone: one step, with the albums to take out](../images/screens/phone-reorganise.png#only-light){ width="300" }
![Reorganise on a phone: one step, with the albums to take out](../images/screens/phone-reorganise-dark.png#only-dark){ width="300" }

1. Open **Shelves → Proposal**, choose **Strict** or **Calm**, and press **Generate a proposal**. Nothing on your shelves changes.
2. **Browse the proposal** and, if you like, adjust it or generate it again.
3. Press **Reorganise: carry it out step by step**. Each step says which albums to take out or put where; tap **Done** once you did.
4. Stop after any round: your table is empty then, and the app knows how your shelves stand.

[The proposal and reorganising](proposal.md) explains every step.

Changed your mind? Until step 3, **Discard** leaves everything as it was. After it, **End the reorganisation** stops where you are. [Versions](shelves.md#versions) has the layout from before, but putting it back changes the app only: your records stay where you put them.

## 🥽 Try something out safely

Much is safe already: a proposal leaves your shelves alone until you carry it out, Move shows what changes first, and **Shelves → Versions → Save version** keeps the layout as it is now.

For anything else, try it on a copy. Stop the app and [make a backup](backup.md#make-a-backup) first.

=== "With uv"

    ```sh
    cp -a data ~/sleeve-shelf-try
    SLEEVE_SHELF_DATA_DIR=~/sleeve-shelf-try SLEEVE_SHELF_PORT=5077 uv run python -m sleeve_shelf
    ```

=== "With Docker"

    ```sh
    docker volume create sleeve-shelf-try
    docker run --rm -i -v sleeve-shelf-try:/data ghcr.io/mark-me/sleeve-shelf:latest \
      tar xzf - -C /data < ~/sleeve-shelf-backup.tar.gz
    docker run -d --name sleeve-shelf-try -p 127.0.0.1:5077:5000 \
      -v sleeve-shelf-try:/data ghcr.io/mark-me/sleeve-shelf:latest
    ```

Open <http://127.0.0.1:5077>: what you do there stays there. Don't sync both with Discogs at the same time, as they share its limit, and don't put a copy online: it holds your Discogs token.
