---
icon: lucide/scan-search
---

# Which one is this?

| Release | Status | Issue | Related |
| ------- | ------ | ----- | ------- |
| [v0.10.0](../changelog.md) | Released | — | [User guide](../../user/browsing.md) |

## Why

With a record in hand it is not always clear which album it is, or where it goes back. A photo of the sleeve says so.

## What you see

The [user guide](../../user/browsing.md) describes it as its user meets it.

## Rules

- **Which one is this?** (for visitors too) — a record in hand, which album is it and where does it go back. The button opens the phone's camera; the photo is sent and recognised among the covers kept in the data directory, the large one from Discogs and a cover of one's own alike. Recognised with certainty, the page says where it goes back: the cabinet and shelf, between which two albums, with a link to it on the shelf; an album with no place says so, with a link to its page. Otherwise up to three albums it may be, with their covers large enough to tell volumes of one series apart, and choosing one says where that one goes back. Nothing recognised says so, with how a photo works best. Tried on a phone: the button opens the camera
  - **How** (tried on 17 of the owner's own photos): each cover is described by its corners and edges (ORB features); the features of the photo look for their nearest ones among all covers at once, and the likeliest covers are checked for the photo showing them as one flat square at an angle. *Certain* is 15 or more matches fitting that shape and at least twice as many as for the next one: every cover above that was the right one, while one with 10 was the wrong volume of a series sharing its sleeve. Of the 17 photos 14 were right first, 2 in the three shown (two volumes of Charley Patton), and 1 not found (Ane Brun's *Rarities*, whose cover Discogs has at 160 px only; a cover of one's own helps there). About half a second per photo
  - **Kept**: the features of every cover in `covers/recognition.npz` in the data directory, worked out the first time (some 12 seconds for 1,200 covers) and after that only for a cover that is new; a photo is never kept. The photo is checked before it is read: JPEG, PNG or WebP by its first bytes, at most 16 MB, and no larger than can be read in little memory, as a file of a few KB can hold a photo that takes a gigabyte (when a visitor could have stopped the container with one): 64 megapixels for a baseline JPEG in one scan, as a camera writes it, which is read smaller than taken; 12.5 for a PNG or any other JPEG, of at most 100 scans; 6 for a WebP. One photo is read at a time.

### Settled along the way

- **Which one is this?**: the threshold for certain (15 fitting matches and twice the next one) from 17 photos only; at most three to choose from, and only those with a fitting match or two clear ones; the camera button on Home and on the result, not in the menu; an album recognised but without a place leads the owner to its Manage tab with the suggested spot; OpenCV (headless) as a new dependency
