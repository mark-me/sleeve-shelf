"""Tests for the sorting proposal: generating, browsing, accepting and discarding it."""

import io
import re

import pytest
from openpyxl import Workbook

from sleeve_shelf.web.app import create_app
from sleeve_shelf.config import load_settings, save_settings
from sleeve_shelf.domain import Album, Artist, ProposedPlacement
from sleeve_shelf.persistence import JsonStore

HEADER = ["Locatie", "Vak", "Cluster", "Era-band (artiest)", "Jaar artiest", "Artiest", "Titel",
          "Formaat", "Sorteerjaar (origineel)", "Jaarbron"]
# Deliberately out of order on the shelf: Rock before Jazz, late before early.
LAYOUT = [
    ["Kast", "a", "Jazz", "voor 1960", 1949, "Chet Baker", "Chet", "LP, Album", 1959, "origineel jaar (opgezocht)"],
    ["Kast", "a", "Jazz", "voor 1960", 1949, "Chet Baker", "Sings", "LP, Album", 1954, "origineel jaar (opgezocht)"],
    ["Kast", "a", "Jazz", "voor 1960", 1944, "Art Blakey", "Moanin'", "LP, Album", 1958, "origineel jaar (opgezocht)"],
    ["Kast", "b", "Rock", "1960s", 1967, "The Stooges", "Fun House", "LP, Album", 1970, "origineel jaar (opgezocht)"],
    ["Kast", "b", "Rock", "1960s", 1967, "The Stooges", "Box", "6xLP, Comp + Box", 2010, "origineel jaar (opgezocht)"],
]
SHELVES = [["Kast", "a", 3, "1"], ["Kast", "b", 3, "2"], ["Kast", "c", 3, "3"]]


@pytest.fixture
def client(tmp_path):
    client = create_app(tmp_path / "data").test_client()
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Kastindeling"
    sheet.append(HEADER)
    for row in LAYOUT:
        sheet.append(row)
    sheet = workbook.create_sheet("Vakoverzicht")
    sheet.append(["Locatie", "Vak", "Capaciteit", "Toegankelijkheid"])
    for row in SHELVES:
        sheet.append(row)
    content = io.BytesIO()
    workbook.save(content)
    content.seek(0)
    client.post("/setup/upload", data={"workbook": (content, "layout.xlsx")})
    client.post("/setup/confirm")
    # The shelves here hold exactly three LPs; these tests are about the sorting, so a
    # proposal fills them to the brim (the room left free has a test of its own).
    settings = load_settings(client.application.config["DATA_DIR"])
    settings.shelf_room_percent = 0
    save_settings(client.application.config["DATA_DIR"], settings)
    return client


def test_proposal_is_kept_next_to_the_layout_until_accepted(client):
    before = _shelf_page(client, 1)
    assert "Generate a proposal" in client.get("/proposal/").text

    client.post("/proposal/generate", data={"order": "strict"})

    page = client.get("/proposal/").text
    # Each shelf is 1.5 cm wide: three LPs a shelf; the box set (3 cm) fits nowhere.
    assert "Do not fit (1)" in page and "Box" in page
    assert _shelf_page(client, 1) == before

    proposed = client.get("/browse?layout=proposal&shelf=1").text
    assert "You are browsing the proposal" in proposed
    # Jazz was first on the shelves, so it stays first; within its band the owner's order of
    # the artists and of their albums is kept: Chet Baker before Art Blakey, Chet before Sings.
    assert proposed.index("Chet &middot; 1959") < proposed.index("Sings") < proposed.index("Moanin")
    assert "Fun House" in client.get("/browse?layout=proposal&shelf=2").text
    assert "layout=proposal" in proposed


def test_accepting_makes_the_proposal_the_layout(client):
    client.post("/proposal/generate", data={"order": "strict"})

    assert client.post("/proposal/accept").headers["Location"] == "/browse"

    shelf = _shelf_page(client, 1)
    assert shelf.index("Chet &middot; 1959") < shelf.index("Sings") < shelf.index("Moanin")
    assert "Jazz · before 1960" in shelf
    assert "Box" in client.get("/unplaced").text
    assert "Generate a proposal" in client.get("/proposal/").text


def test_discarding_leaves_everything_as_it_was(client):
    before = _shelf_page(client, 1)
    client.post("/proposal/generate", data={"order": "strict"})

    client.post("/proposal/discard")

    assert _shelf_page(client, 1) == before
    assert "Generate a proposal" in client.get("/proposal/").text
    # Without a proposal the proposal view falls back to the real shelves.
    assert "You are browsing the proposal" not in client.get("/browse?layout=proposal").text


def test_showcase_shelves_and_shelves_without_width_are_skipped(client):
    client.post("/storage/shelves/1", data={"name": "a", "width_cm": "1.5", "type": "top_loader",
                                             "layer": "", "is_showcase": "on"})
    client.post("/storage/shelves/3", data={"name": "c", "width_cm": "", "type": "", "layer": ""})
    page = client.get("/proposal/").text
    assert "showcase" in page and "no width set" in page

    client.post("/proposal/generate", data={"order": "strict"})

    page = client.get("/proposal/").text
    assert "showcase, kept as it is" in page and "no width, not filled" in page
    # The showcase keeps its three albums; of the two others only shelf b is left to fill,
    # where the LP fits and the box set does not.
    assert "Do not fit (1)" in page


def _shelf_page(client, shelf_id):
    """A shelf as Browse shows it, without the nonce that differs with every request."""
    page = client.get(f"/browse?shelf={shelf_id}").text
    return re.sub(r'nonce="[^"]*"', 'nonce=""', page)


def _add_new_artist(client):
    export = (
        "Catalog#,Artist,Title,Label,Format,Rating,Released,release_id\n"
        'X,New Band,Debut,Label,"LP, Album",,2021,111\n'
    )
    client.post("/discogs/import", data={"export": (io.BytesIO(export.encode()), "c.csv")})
    client.post("/discogs/import/confirm")


def test_artists_to_check_are_those_without_cluster_or_start_year(client):
    _add_new_artist(client)

    to_check = client.get("/artists/?show=attention").text

    # Without a search the list goes one letter at a time.
    assert "Chet Baker" in client.get("/artists/?letter=C").text
    assert "New Band" in client.get("/artists/?letter=n").text
    assert "New Band" not in client.get("/artists/?letter=C").text
    assert "New Band" in to_check and "Chet Baker" not in to_check
    assert "New Band" in client.get("/artists/?q=new").text
    assert "No artist matches." in client.get("/artists/?q=zappa").text


def test_start_year_and_cluster_can_be_set_for_an_artist(client):
    _add_new_artist(client)
    page = client.get("/artists/4?tab=manage").text
    assert "wikipedia.org" in page and "search=new%20band" in page
    assert "Era band: unknown" in page

    bad = client.post("/artists/4", data={"start_year": "long ago", "cluster_id": ""})
    assert bad.status_code == 400 and "has to be a year" in bad.text

    client.post("/artists/4", data={"start_year": "1968", "cluster_id": "2", "new_cluster": ""})

    page = client.get("/artists/4?tab=manage").text
    assert "Era band: 1960s" in page and 'value="1968"' in page
    assert "New Band" not in client.get("/artists/?show=attention").text
    # The new band now sorts into Rock, in the 1960s band, after The Stooges? No: before, by name.
    client.post("/proposal/generate", data={"order": "strict"})
    shelf = client.get("/browse?layout=proposal&shelf=2").text
    assert shelf.index("Debut") < shelf.index("Fun House")


def test_an_artist_can_get_a_cluster_of_its_own(client):
    client.post("/artists/1", data={"start_year": "1949", "cluster_id": "1", "new_cluster": "Chet Baker"})

    page = client.get("/artists/1?tab=manage").text
    assert '<option value="3" selected>Chet Baker</option>' in page
    assert "Chet Baker" in client.get("/artists/?q=chet").text


def test_a_proposed_cluster_can_be_confirmed_from_the_list(client):
    _add_new_artist(client)
    from sleeve_shelf.domain import Album, Style
    from sleeve_shelf.persistence import JsonStore

    store = JsonStore(client.application.config["DATA_DIR"])
    store.save(Style, [Style(1, "Garage Rock", 2)])
    albums = store.load(Album)
    albums[-1].style_ids = [1]
    store.save(Album, albums)
    client.post("/proposal/generate", data={"order": "strict"})
    client.post("/proposal/accept")

    listed = client.get("/artists/?show=attention").text
    assert "proposed" in listed and "/artists/4/confirm" in listed

    client.post("/artists/4/confirm", data={"next": "/artists/?show=attention"})

    assert "/artists/4/confirm" not in client.get("/artists/?q=new").text


def test_settings_change_the_album_widths(client):
    page = client.get("/settings/").text
    assert 'value="0.5"' in page and "your albums need" in page

    bad = client.post("/settings/", data={"base_width_cm": "0", "surcharge_180_gram_cm": "x",
                                          "surcharge_gatefold_cm": "0.2"})
    assert bad.status_code == 400
    assert "above zero" in bad.text and "A surcharge has to be" in bad.text

    client.post("/settings/", data={"base_width_cm": "0,4", "surcharge_180_gram_cm": "0.1",
                                    "surcharge_gatefold_cm": "0.2", "discogs_token": "abcd1234"})

    page = client.get("/settings/").text
    assert 'value="0.4"' in page and "••••1234" in page and "abcd" not in page
    # Narrower albums: more of them fit on a 1.5 cm shelf (three at 0.5, now 0.4 each).
    client.post("/proposal/generate", data={"order": "strict"})
    assert "Albums proposed" in client.get("/proposal/").text
    from sleeve_shelf.domain import Album
    from sleeve_shelf.persistence import JsonStore

    albums = JsonStore(client.application.config["DATA_DIR"]).load(Album)
    assert albums[0].computed_width_cm == 0.4


def test_a_location_rule_sends_a_cluster_to_its_cabinet(client):
    client.post("/storage/cabinets/new", data={"name": "Extern"})
    client.post("/storage/cabinets/2/shelves/new", data={"name": "x", "width_cm": "5", "type": "", "layer": ""})
    assert "No rules yet" in client.get("/rules/").text

    wrong = client.post("/rules/new", data={"target_type": "cluster", "target": "Nope", "cabinet_id": "2"},
                        follow_redirects=True)
    assert "Choose a name from the list." in wrong.text
    client.post("/rules/new", data={"target_type": "cluster", "target": "rock", "cabinet_id": "2",
                                    "note": "other room"})
    client.post("/rules/new", data={"target_type": "album", "target": "Chet Baker — Sings", "cabinet_id": "2"})

    page = client.get("/rules/").text
    assert "Rules (2)" in page and "other room" in page and "Rock &rarr; Extern" in page

    client.post("/proposal/generate", data={"order": "strict"})

    extern = client.get("/browse?layout=proposal&shelf=4").text
    # The whole Rock cluster, box set included now that there is room, and the one Jazz album.
    assert "Fun House" in extern and "Box" in extern and "Sings" in extern
    kast = client.get("/browse?layout=proposal&shelf=1").text
    assert "Moanin" in kast and "Sings" not in kast and "Fun House" not in kast

    client.post("/rules/1/delete")
    assert "Rules (1)" in client.get("/rules/").text


def test_layout_shows_shelves_as_blocks_per_artist(client):
    page = client.get("/layout/").text

    assert 'data-shelf="1"' in page and 'data-list="0"' in page
    # Chet Baker's two albums stand together and form one block; Art Blakey is single.
    assert 'data-albums="1,2"' in page and 'data-albums="3"' in page
    # A block's name leads to its artist.
    assert 'class="ss-block-name" href="/artists/1"' in page
    assert "Every move is saved at once" in page


def test_dragging_saves_the_new_contents_of_the_shelves(client):
    # Art Blakey to the front of shelf a, and Fun House from shelf b into its middle.
    moved = client.post("/layout/move", json={"shelves": {"1": [3, 4, 1, 2], "2": [5]}})

    assert moved.status_code == 200
    assert moved.get_json()["shelves"]["1"] == {"albums": 4, "filled_cm": 2.0}
    shelf = _shelf_page(client, 1)
    assert shelf.index("Moanin") < shelf.index("Fun House") < shelf.index("Sings")

    # Dropping an album in the tray takes it off its shelf.
    client.post("/layout/move", json={"shelves": {"2": [], "0": [5]}})
    assert "Box" in client.get("/unplaced").text
    assert 'data-list="0"' in client.get("/layout/").text


def test_a_move_that_would_lose_or_invent_albums_is_refused(client):
    before = _shelf_page(client, 1)

    for shelves in ({"1": [1, 2]}, {"1": [1, 2, 3, 99]}, {"99": [1]}, {"1": [1, 1, 2, 3]}):
        assert client.post("/layout/move", json={"shelves": shelves}).status_code == 409
    assert client.post("/layout/move", json={}).status_code == 400

    assert _shelf_page(client, 1) == before


def test_the_proposal_is_adjusted_without_touching_the_shelves(client):
    client.post("/proposal/generate", data={"order": "strict"})
    before = _shelf_page(client, 1)

    page = client.get("/layout/?layout=proposal").text
    assert "You are adjusting the proposal" in page
    moved = client.post("/layout/move?layout=proposal", json={"shelves": {"1": [1, 3, 2]}})

    assert moved.status_code == 200
    proposed = client.get("/browse?layout=proposal&shelf=1").text
    assert proposed.index("Chet &middot; 1959") < proposed.index("Moanin") < proposed.index("Sings")
    assert _shelf_page(client, 1) == before


def test_a_move_by_hand_can_be_put_back_from_a_version(client):
    before = _shelf_page(client, 1)
    versions = client.get("/versions/").text
    assert "Saved versions (1)" in versions and "current" in versions

    client.post("/layout/move", json={"shelves": {"1": [3, 2, 1]}})
    assert _shelf_page(client, 1) != before
    page = client.get("/versions/").text
    assert "changes that are not in any version yet" in page and "/restore" in page

    import re

    name = re.search(r"/versions/([\w-]+)/restore", page).group(1)
    restored = client.post(f"/versions/{name}/restore", follow_redirects=True)

    assert "The version has been put back." in restored.text
    assert _shelf_page(client, 1) == before
    # The moved layout was saved first, so restoring can itself be undone.
    assert "Saved versions (2)" in restored.text and "before restoring" in restored.text


def test_the_layout_can_be_saved_under_a_name(client):
    client.post("/layout/move", json={"shelves": {"1": [3, 2, 1]}})

    client.post("/versions/save", data={"label": "After the Move!"})

    page = client.get("/versions/").text
    assert "after the move" in page and "already saved" in page


def test_a_version_naming_a_removed_shelf_leaves_those_albums_out(client):
    client.post("/layout/move", json={"shelves": {"1": [1, 2], "3": [3]}})
    client.post("/versions/save", data={"label": "three"})
    client.post("/layout/move", json={"shelves": {"1": [1, 2, 3], "3": []}})
    client.post("/storage/shelves/3/delete")
    page = client.get("/versions/").text
    name = next(part.split("/restore")[0] for part in page.split("/versions/")[1:] if "--three" in part)

    restored = client.post(f"/versions/{name}/restore", follow_redirects=True)

    assert "1 album of that version no longer exists or lost its shelf" in restored.text
    assert "Moanin" in client.get("/unplaced").text


def test_clusters_can_be_reordered_renamed_and_merged(client):
    page = client.get("/clusters/").text
    assert page.index(">Jazz<") < page.index(">Rock<")

    client.post("/clusters/2/move", data={"direction": "up"})
    page = client.get("/clusters/").text
    assert page.index(">Rock<") < page.index(">Jazz<")
    # The proposal follows the new order: Rock now comes first on the shelves.
    client.post("/proposal/generate", data={"order": "strict"})
    assert "Fun House" in client.get("/browse?layout=proposal&shelf=1").text

    client.post("/clusters/1", data={"name": "Jazz: Cool"})
    assert "Jazz: Cool" in client.get("/clusters/").text
    assert client.post("/clusters/1", data={"name": " "}).status_code == 400

    assert "Tick at least two" in client.post("/clusters/merge", data={"cluster": "1"},
                                              follow_redirects=True).text
    client.post("/clusters/merge", data={"cluster": ["1", "2"], "name": "Everything"})

    page = client.get("/clusters/").text
    assert "Everything" in page and "Rock" not in page
    assert "Only the artists in the cluster “Everything”" in client.get("/artists/?cluster=1").text
    assert "The Stooges" in client.get("/artists/?cluster=1").text


def test_a_style_can_be_pointed_at_another_cluster_and_an_empty_cluster_removed(client):
    from sleeve_shelf.domain import Style
    from sleeve_shelf.persistence import JsonStore

    store = JsonStore(client.application.config["DATA_DIR"])
    store.save(Style, [Style(1, "Cool Jazz", 2)])
    assert "Cool Jazz" in client.get("/clusters/2").text

    client.post("/clusters/styles/1", data={"cluster_id": "1", "next": "/clusters/2"})

    assert store.load(Style) == [Style(1, "Cool Jazz", 1)]
    refused = client.post("/clusters/1/delete", follow_redirects=True)
    assert "Only a cluster without artists" in refused.text
    client.post("/artists/3", data={"start_year": "1967", "cluster_id": "1", "new_cluster": ""})
    client.post("/clusters/2/delete")
    assert ">Rock<" not in client.get("/clusters/").text


def test_dashboard_sums_up_and_lists_what_is_waiting(client):
    _add_new_artist(client)

    page = client.get("/dashboard/").text

    # One LP without a place: the albums tile says so and leads there.
    assert "without a place" in page and 'class="ss-stat ss-stat-link ss-stat-wide" href="/unplaced"' in page
    assert 'href="/artists/"><div class="ss-stat-number">' in page
    assert "1 artist without a confirmed cluster or a start year" in page
    assert "1 box set or bundle with a rough width" in page
    assert "1 LP without a place" in page
    assert "The current layout is saved." in page
    assert "no longer in your Discogs collection" not in page
    # The steps towards a new layout, each with what is left to do.
    steps = page[page.index('id="steps"'):page.index("Last saved version")]
    titles = ["Bring the collection up to date", "Go through the suggested artist families",
              "Check the cluster and start year of your artists", "Put the clusters in the order",
              "Measure your shelves", "Pin what has to stand", "Generate a proposal"]
    assert [steps.index(title) for title in titles] == sorted(steps.index(title) for title in titles)
    assert "1 to do" in steps and "done" in steps and "not generated" in steps
    client.post("/proposal/generate", data={"order": "strict"})
    assert "waiting for you" in client.get("/dashboard/").text
    client.post("/proposal/discard")

    store = JsonStore(client.application.config["DATA_DIR"])
    albums = store.load(Album)
    albums[0].left_discogs = True
    store.save(Album, albums)
    assert "1 album no longer in your Discogs collection" in client.get("/dashboard/").text
    albums[0].kept_after_discogs = True
    store.save(Album, albums)
    assert "no longer in your Discogs collection" not in client.get("/dashboard/").text


def test_a_box_set_gets_its_measured_width(client):
    page = client.get("/albums/widths").text
    assert "To measure (1)" in page and "Box" in page and "Estimate: 3.0 cm" in page
    assert "/albums/widths" in client.get("/dashboard/").text

    bad = client.post("/albums/5/width", data={"width_cm": "thick"}, follow_redirects=True)
    assert "above zero" in bad.text

    client.post("/albums/5/width", data={"width_cm": "1,4"})

    page = client.get("/albums/widths").text
    assert "To measure (0)" in page and "Measured (1)" in page and 'value="1.4"' in page
    assert "rough width" not in client.get("/dashboard/").text
    # At 1.4 cm the box set fits on a 1.5 cm shelf, where 3 cm fitted nowhere.
    client.post("/proposal/generate", data={"order": "strict"})
    assert "Do not fit (0)" in client.get("/proposal/").text
    # The measured width survives a change of the width settings.
    client.post("/settings/", data={"base_width_cm": "0.5", "surcharge_180_gram_cm": "0.15",
                                    "surcharge_gatefold_cm": "0.2"})
    assert 'value="1.4"' in client.get("/albums/widths").text

    client.post("/albums/5/width", data={"width_cm": ""})
    assert "To measure (1)" in client.get("/albums/widths").text


def test_layout_has_a_tab_per_room_once_there_is_more_than_one(client):
    assert 'class="ss-tabs' not in client.get("/layout/").text

    client.post("/storage/cabinets/1", data={"name": "Kast", "location": "Woonkamer"})
    client.post("/storage/cabinets/new", data={"name": "Extern", "location": "Zolder"})
    client.post("/storage/cabinets/2/shelves/new", data={"name": "x", "width_cm": "5", "type": "", "layer": ""})

    first = client.get("/layout/").text
    assert 'class="ss-tabs' in first and "Woonkamer" in first and "Zolder" in first
    assert 'data-shelf="1"' in first and 'data-shelf="4"' not in first

    attic = client.get("/layout/?room=Zolder").text
    assert 'data-shelf="4"' in attic and 'data-shelf="1"' not in attic
    # The tray of unplaced albums is there in every room.
    assert 'data-list="0"' in attic
    # An unknown room falls back to the first.
    assert 'data-shelf="1"' in client.get("/layout/?room=Kelder").text


def test_an_album_has_a_page_of_its_own(client):
    page = client.get("/albums/1").text

    assert "<h1>Chet</h1>" in page and "Chet Baker" in page
    assert "Kast &middot; a" in page and re.search(r'ss-cluster" style="--cluster: [^"]+">Jazz</span> voor 1960', page)
    # A search result leads to it; the place beside it to the shelf.
    assert 'href="/albums/1">Chet &middot; 1959</a>' in client.get("/browse?q=chet").text
    assert "1959 &middot; confirmed by hand" in page
    assert "No location rule applies" not in page
    assert "No location rule applies" in client.get("/albums/1?tab=manage").text
    assert client.get("/albums/99").status_code == 404
    # It is reached from the shelf in Browse and from the artist's page.
    assert 'href="/albums/1"' in _shelf_page(client, 1)
    assert 'href="/albums/1"' in client.get("/artists/1").text


def test_album_page_shows_the_cover_once_there_is_one(client):
    from sleeve_shelf.domain import Album
    from sleeve_shelf.persistence import JsonStore

    assert "ss-cover" not in client.get("/albums/1").text

    store = JsonStore(client.application.config["DATA_DIR"])
    albums = store.load(Album)
    albums[0].cover_url = "https://i.discogs.com/chet-150.jpg"
    store.save(Album, albums)

    page = client.get("/albums/1").text
    assert 'src="https://i.discogs.com/chet-150.jpg"' in page and 'width="150"' in page
    # Without a large image there is nothing to enlarge.
    assert "ss-cover-zoom" not in page

    albums[0].cover_image_url = "https://i.discogs.com/chet-600.jpg"
    store.save(Album, albums)
    page = client.get("/albums/1").text
    assert 'data-bs-target="#cover-large"' in page
    # The large image is named, but not loaded until the pop-up opens.
    assert 'data-src="https://i.discogs.com/chet-600.jpg"' in page
    assert 'src="https://i.discogs.com/chet-600.jpg"' not in page.replace("data-src", "data-x")
    # The other album of the artist has none, and its page keeps no empty square.
    assert "ss-cover" not in client.get("/albums/2").text


def test_the_rules_that_apply_are_shown_with_the_one_that_decides(client):
    client.post("/storage/cabinets/new", data={"name": "Extern"})
    client.post("/rules/new", data={"target_type": "cluster", "target": "Jazz", "cabinet_id": "1"})
    client.post("/rules/new", data={"target_type": "artist", "target": "Chet Baker", "cabinet_id": "2",
                                    "note": "other room"})

    artist = client.get("/artists/1?tab=manage").text
    assert "Chet Baker &rarr; Extern" in artist and "Jazz &rarr; Kast" in artist
    assert artist.index("Rule for the artist") < artist.index("Rule for the cluster")
    assert artist.count(">decides<") == 1 and "overruled" in artist

    client.post("/rules/new", data={"target_type": "album", "target": "Chet Baker — Sings", "cabinet_id": "1"})
    album = client.get("/albums/2?tab=manage").text
    assert album.index("Rule for this album") < album.index("Rule for the artist")
    # Another artist in the cluster only has the cluster's rule.
    blakey = client.get("/artists/2?tab=manage").text
    assert "Rule for the cluster" in blakey and "Rule for the artist" not in blakey


def _move(client, kind, item_id, shelf, how="end"):
    return client.post("/move/", data={"kind": kind, "id": str(item_id), "how": how, "shelf": str(shelf)})


def test_an_album_can_be_moved_from_the_move_screen(client):
    assert 'href="/move/?kind=album&amp;id=1"' in client.get("/albums/1?tab=manage").text
    _move(client, "album", 1, 2)

    assert "Chet &middot; 1959" not in _shelf_page(client, 1)
    shelf_b = _shelf_page(client, 2)
    # It goes to the end of the shelf, after what stood there.
    assert shelf_b.index("Fun House") < shelf_b.index("Chet &middot; 1959")
    assert "Kast &middot; b" in client.get("/albums/1").text
    # A version from before the move can be put back.
    assert "/restore" in client.get("/versions/").text

    _move(client, "album", 1, 0)
    assert "Not on a shelf" in client.get("/albums/1").text
    assert "Chet" in client.get("/unplaced").text
    assert _move(client, "album", 1, 99).status_code == 400


def test_all_albums_of_an_artist_can_be_moved_at_once(client):
    _move(client, "artist", 1, 3)

    shelf_c = client.get("/browse?shelf=3").text
    # Both albums, in the order they stood in: Chet before Sings.
    assert shelf_c.index("Chet &middot; 1959") < shelf_c.index("Sings")
    assert "Moanin" in _shelf_page(client, 1)


def test_width_can_be_set_on_the_album_page(client):
    assert "A box set or bundle" in client.get("/albums/5?tab=manage").text

    saved = client.post("/albums/5/width", data={"width_cm": "1,4", "next": "album"})

    assert saved.headers["Location"].endswith("/albums/5?tab=manage")
    page = client.get("/albums/5?tab=manage").text
    assert 'value="1.4"' in page and "A box set or bundle" not in page
    bad = client.post("/albums/5/width", data={"width_cm": "x", "next": "album"}, follow_redirects=True)
    assert "above zero" in bad.text and "<h1>Box</h1>" in bad.text


def _make_showcase(client):
    """Shelf a (Chet, Sings, Moanin') becomes a showcase; Sings goes to shelf c to stay shelved."""
    client.post("/layout/move", json={"shelves": {"1": [1, 3], "3": [2]}})
    client.post("/storage/shelves/1", data={"name": "a", "width_cm": "35", "type": "top_loader",
                                             "layer": "", "is_showcase": "on"})


def test_showcase_lists_each_artists_sample_next_to_the_rest(client):
    assert "No shelf is a showcase yet" in client.get("/showcase/").text
    _make_showcase(client)

    page = client.get("/showcase/").text

    # Chet Baker shows one of his two albums; Art Blakey's only album is all on display.
    assert "1 of 2 albums on display · 50%" in page
    assert "1 of 1 albums on display · 100%" in page
    assert page.count("everything is on display") == 1
    # Two LPs of 0.5 cm in a 35 cm top-loader that may be 60% full.
    assert "of 21.0 cm to keep flipping (60% of 35.0 cm)" in page
    assert "holds more than leaves room" not in page


def test_exchanging_keeps_as_many_albums_on_both_shelves(client):
    _make_showcase(client)

    client.post("/showcase/swap", data={"shown": "1", "shelved": "2", "anchor": "x"})

    # Sings now stands where Chet stood in the showcase, and Chet where Sings stood.
    showcase = _shelf_page(client, 1)
    assert showcase.index("Sings") < showcase.index("Moanin") and "Chet &middot; 1959" not in showcase
    assert "Chet &middot; 1959" in client.get("/browse?shelf=3").text
    assert "/restore" in client.get("/versions/").text

    # Not with another artist's album, nor between two albums that are both shelved.
    for shown, shelved in (("2", "4"), ("1", "4")):
        refused = client.post("/showcase/swap", data={"shown": shown, "shelved": shelved},
                              follow_redirects=True)
        assert "can’t be exchanged" in refused.text


def test_a_proposal_leaves_the_showcase_as_it_is(client):
    _make_showcase(client)

    client.post("/proposal/generate", data={"order": "strict"})

    page = client.get("/proposal/").text
    assert "showcase, kept as it is" in page
    client.post("/proposal/accept")
    showcase = _shelf_page(client, 1)
    assert "Chet &middot; 1959" in showcase and "Moanin" in showcase
    # The albums on display took no place in the row: Sings leads the first ordinary shelf.
    assert "Sings" in _shelf_page(client, 2)


def test_the_bands_before_counting_as_a_sideman_are_a_setting(client):
    from sleeve_shelf.config import load_settings

    form = {"base_width_cm": "0.5", "surcharge_180_gram_cm": "0.15", "surcharge_gatefold_cm": "0.2"}
    assert 'name="sideman_bands" inputmode="numeric" value="4"' in client.get("/settings/").text

    bad = client.post("/settings/", data={**form, "sideman_bands": "0"})
    assert bad.status_code == 400 and "whole number from 1 to 20" in bad.text

    client.post("/settings/", data={**form, "sideman_bands": "6"})
    assert load_settings(client.application.config["DATA_DIR"]).sideman_bands == 6
    assert 'value="6"' in client.get("/settings/").text


def test_showcase_fill_is_a_setting_and_a_full_top_loader_is_flagged(client):
    _make_showcase(client)
    bad = client.post("/settings/", data={"base_width_cm": "0.5", "surcharge_180_gram_cm": "0.15",
                                          "surcharge_gatefold_cm": "0.2", "showcase_fill_percent": "150"})
    assert bad.status_code == 400 and "whole percentage" in bad.text

    client.post("/settings/", data={"base_width_cm": "0.5", "surcharge_180_gram_cm": "0.15",
                                    "surcharge_gatefold_cm": "0.2", "showcase_fill_percent": "2"})

    page = client.get("/showcase/").text
    assert "(2% of 35.0 cm)" in page and "holds more than leaves room" in page
    assert 'value="2"' in client.get("/settings/").text


def test_a_removed_shelf_does_not_come_back_as_another_in_an_older_version(client):
    # Art Blakey moves to shelf c; that layout is saved; then c is emptied and removed.
    client.post("/layout/move", json={"shelves": {"1": [1, 2], "3": [3]}})
    client.post("/versions/save", data={"label": "three"})
    client.post("/layout/move", json={"shelves": {"1": [1, 2, 3], "3": []}})
    client.post("/storage/shelves/3/delete")

    # A new shelf gets a number of its own, not the removed one's.
    client.post("/storage/cabinets/1/shelves/new", data={"name": "new", "width_cm": "5", "type": "", "layer": ""})
    assert "/storage/shelves/4" in client.get("/storage/").text
    assert "/storage/shelves/3\"" not in client.get("/storage/").text

    import re

    page = client.get("/versions/").text
    name = next(n for n in re.findall(r"/versions/([\w-]+)/restore", page) if n.endswith("--three"))
    client.post(f"/versions/{name}/restore")

    # The album that stood on the removed shelf is left out, not put on the new shelf.
    assert "Moanin" not in client.get("/browse?shelf=4").text
    assert "Moanin" in client.get("/unplaced").text


def _set_cabinet_aside(client):
    """A second cabinet, kept outside the sorting, with one wide shelf that holds Fun House."""
    client.post("/storage/cabinets/new", data={"name": "Overflow", "location": "",
                                               "outside_sorting": "on"})
    client.post("/storage/cabinets/2/shelves/new", data={"name": "x", "width_cm": "5", "type": "",
                                                         "layer": ""})
    client.post("/layout/move", json={"shelves": {"2": [5], "4": [4]}})


def test_a_cabinet_outside_the_sorting_is_left_as_it_is(client):
    _set_cabinet_aside(client)
    assert "outside the sorting" in client.get("/storage/").text
    assert "checked" in client.get("/storage/cabinets/2").text
    assert "outside the sorting" in client.get("/browse?shelf=4").text
    assert "outside the sorting" not in _shelf_page(client, 1)
    # Fun House stays where it is, so four albums are left to place.
    assert "outside the sorting, kept as it is" in client.get("/proposal/").text

    client.post("/proposal/generate", data={"order": "strict"})

    page = client.get("/proposal/").text
    assert "outside the sorting, kept as it is" in page
    # The box set (3 cm) would fit the 5 cm shelf, but nothing is added there.
    assert "Do not fit (1)" in page
    client.post("/proposal/accept")
    aside = client.get("/browse?shelf=4").text
    assert "Fun House" in aside and "1 album" in aside and "Moanin" not in aside
    assert "Fun House" not in client.get("/unplaced").text


def test_the_switch_can_be_turned_off_again(client):
    _set_cabinet_aside(client)

    client.post("/storage/cabinets/2", data={"name": "Overflow", "location": ""})
    client.post("/proposal/generate", data={"order": "strict"})

    page = client.get("/proposal/").text
    assert "outside the sorting" not in page and "Do not fit (0)" in page


def _connect_new_band(client, member_ids):
    """New Band, with a style that points to Jazz, as a band of the given Discogs artists."""
    from datetime import datetime

    from sleeve_shelf.domain import Artist, ArtistEnrichment, Style

    _add_new_artist(client)
    store = JsonStore(client.application.config["DATA_DIR"])
    artists = store.load(Artist)
    for artist in artists:
        artist.discogs_artist_id = artist.id * 100
    store.save(Artist, artists)
    store.save(Style, [Style(1, "Hard Bop", 1)])
    albums = store.load(Album)
    albums[-1].style_ids = [1]
    store.save(Album, albums)
    store.save(
        ArtistEnrichment,
        [ArtistEnrichment(400, None, None, datetime(2026, 10, 12), member_ids, (), ())],
    )
    return store


def test_a_new_artist_is_proposed_the_cluster_of_whom_discogs_connects_it_to(client):
    from sleeve_shelf.domain import ArtistClusterAssignment

    # Only The Stooges (Rock) are in New Band: a band of their own. A family is suggested
    # for it too, but the cluster is proposed whether or not that is accepted.
    store = _connect_new_band(client, (300,))

    assert "New Band" in client.get("/families/").text
    page = client.get("/artists/4?tab=manage").text
    assert "Going by whom Discogs connects this artist to: Rock, the cluster of" in page
    assert '<a href="/artists/3">The Stooges</a>.' in page
    assert "A sorting proposal goes by that, before the styles." in page
    # The styles say something else, and are still shown next to it.
    assert "Going by the Discogs styles of the albums: Jazz." in page

    client.post("/proposal/generate", data={"order": "strict"})
    client.post("/proposal/accept")

    proposed = next(a for a in store.load(ArtistClusterAssignment) if a.artist_id == 4)
    assert (proposed.cluster_id, proposed.confirmed) == (2, False)


def test_a_band_shared_by_two_artists_is_an_indication_and_the_styles_decide(client):
    from sleeve_shelf.domain import ArtistClusterAssignment

    # Art Blakey (Jazz, one album) and The Stooges (Rock, two) are both in New Band.
    store = _connect_new_band(client, (200, 300))

    page = client.get("/artists/4?tab=manage").text
    assert "Discogs loosely connects this artist to Rock, the cluster of" in page
    assert "a sorting proposal goes by the styles" in page
    # The members are listed with a link, whether or not they decide anything; and each of
    # them lists the band in turn, though its own cluster is long confirmed.
    artist = client.get("/artists/4").text
    assert "Related artists" in artist and "Members" in artist
    assert '<a class="ss-row-artist" href="/artists/2">Art Blakey</a>' in artist
    stooges = client.get("/artists/3").text
    assert "Member of" in stooges and 'href="/artists/4">New Band</a>' in stooges
    assert "no cluster yet" in stooges
    assert "Related artists" not in client.get("/artists/1").text
    assert "Going by the Discogs styles of the albums: Jazz." in page

    client.post("/proposal/generate", data={"order": "strict"})
    client.post("/proposal/accept")

    proposed = next(a for a in store.load(ArtistClusterAssignment) if a.artist_id == 4)
    assert (proposed.cluster_id, proposed.confirmed) == (1, False)


def _buy(client, artist, title, release_id=222):
    export = (
        "Catalog#,Artist,Title,Label,Format,Rating,Released,release_id\n"
        f'X,{artist},{title},Label,"LP, Album",,1973,{release_id}\n'
    )
    client.post("/discogs/import", data={"export": (io.BytesIO(export.encode()), "c.csv")})
    client.post("/discogs/import/confirm")
    # The albums on the shelves have no release yet, so the purchase is first taken for one
    # of them; saying it is a different album adds it.
    from sleeve_shelf.domain import MatchProposal

    store = JsonStore(client.application.config["DATA_DIR"])
    for proposal in store.load(MatchProposal):
        client.post(f"/discogs/matches/{proposal.album_id}/reject")


def test_a_new_album_of_an_artist_on_the_shelves_is_suggested_a_spot_and_put_there(client):
    _buy(client, "The Stooges", "Raw Power")
    before = _shelf_page(client, 2)

    listed = client.get("/unplaced").text
    # Next to the artist's own albums on shelf b; the shelf (1.5 cm, 3.5 cm of albums) is full.
    assert "Suggested:" in listed and "Kast &rsaquo; b" in listed
    assert "Put it there" in listed
    # An estimated width is said once below the list, and in full on the album's own page.
    assert "The shelf then holds" not in listed and "would go over their estimated width" in listed
    assert "The shelf then holds" in client.get("/albums/6?tab=manage").text
    # Nothing has moved yet.
    assert _shelf_page(client, 2) == before
    # The album's first tab says it waits; the spot and the button are on Manage.
    assert "This album stands on no shelf yet." in client.get("/albums/6").text
    page = client.get("/albums/6?tab=manage").text
    assert "Suggested spot" in page and "With the other albums of the artist, by year." in page

    placed = client.post("/albums/6/place", data={"back": "list"}, follow_redirects=True)

    assert "Raw Power now stands on" in placed.text and "Suggested:" not in placed.text
    shelf = _shelf_page(client, 2)
    assert "Raw Power" in shelf and shelf.index("Fun House") < shelf.index("Raw Power")
    assert "/restore" in client.get("/versions/").text
    assert "Suggested spot" not in client.get("/albums/6?tab=manage").text
    assert "This album stands on no shelf yet." not in client.get("/albums/6").text


def test_an_album_of_an_artist_without_a_cluster_gets_no_spot_until_the_artist_has_one(client):
    _add_new_artist(client)

    assert "No spot yet: the artist has no cluster." in client.get("/unplaced").text
    assert "No spot can be suggested yet" in client.get("/albums/6?tab=manage").text
    # Asking to place it does nothing.
    client.post("/albums/6/place", data={"back": "album"})
    assert "Debut" in client.get("/unplaced").text

    client.post("/artists/4", data={"start_year": "", "cluster_id": "1", "new_cluster": ""})

    page = client.get("/albums/6?tab=manage").text
    # A new artist in Jazz: on shelf a, with the Jazz artists that stand there.
    assert "Suggested spot" in page and "Kast &rsaquo; a" in page
    client.post("/albums/6/place", data={"back": "album"})
    assert "Debut" in _shelf_page(client, 1)
    assert "Put at the suggested spot." in client.get("/albums/6?placed=1").text


def test_a_spot_follows_a_location_rule_and_leaves_kept_shelves_alone(client):
    from sleeve_shelf.domain import LocationRule, LocationRuleTarget

    _buy(client, "The Stooges", "Raw Power")
    client.post("/storage/cabinets/new", data={"name": "Case", "location": ""})
    client.post("/storage/cabinets/2/shelves/new", data={"name": "x", "width_cm": "5", "type": "",
                                                         "layer": ""})
    store = JsonStore(client.application.config["DATA_DIR"])
    store.save(LocationRule, [LocationRule(1, LocationRuleTarget.ALBUM, 6, 2)])

    # Bound to a cabinet nothing stands in: it opens that cabinet, and fits there.
    page = client.get("/albums/6?tab=manage").text
    assert "Case &rsaquo; x" in page and "as the first album there" in page
    assert "Nothing stands in that cabinet yet." in page and "It fits: 4.5 cm is left" in page

    # Without the rule, and with the artist's shelf kept outside the sorting, the spot is
    # found elsewhere: with the cluster's neighbours in the order of the clusters.
    store.save(LocationRule, [])
    client.post("/storage/cabinets/1", data={"name": "Kast", "location": "", "outside_sorting": "on"})
    page = client.get("/albums/6?tab=manage").text
    assert "Suggested spot" not in page
    assert "nothing stands on the shelves it could go to" in page


def test_the_dashboard_lists_what_is_to_place_until_it_stands_on_a_shelf(client):
    assert "To place" not in client.get("/dashboard/").text
    _buy(client, "The Stooges", "Raw Power")

    page = client.get("/dashboard/").text
    assert "To place" in page and "Raw Power" in page
    # What a sync or import added is marked as new, with the day it came in.
    from datetime import date

    assert f'title="Added on {date.today().isoformat()}">New</span>' in page
    assert ">New</span>" in client.get("/unplaced").text
    assert "Suggested:" in page and "Kast &rsaquo; b" in page
    assert "1 LP without a place" in page

    placed = client.post("/albums/6/place", data={"back": "dashboard"}, follow_redirects=True)

    # Put on its shelf from the Dashboard, it is gone from the list and from the counters.
    assert "Raw Power now stands on" in placed.text
    assert "To place" not in placed.text and "LP without a place" not in placed.text
    assert "Raw Power" in _shelf_page(client, 2)


def test_the_dashboard_shows_the_first_few_to_place_and_links_to_the_rest(client):
    for number, title in enumerate(("One", "Two", "Three", "Four", "Five", "Six", "Seven")):
        _buy(client, "The Stooges", title, 300 + number)

    page = client.get("/dashboard/").text

    assert page.count("Put it there") == 3
    assert "And 4 more to place" in page


def test_an_album_from_the_workbook_is_not_marked_as_new_and_a_purchase_comes_first(client):
    # The box set leaves its shelf: an album that was there from the start, now without a place.
    _move(client, "album", 5, 0)
    assert ">New</span>" not in client.get("/dashboard/").text

    _buy(client, "The Stooges", "Raw Power")

    page = client.get("/dashboard/").text
    assert page.count(">New</span>") == 1
    assert page.index("Raw Power") < page.index("Box &middot; 2010")


def test_a_block_can_be_sent_to_the_end_of_a_shelf_without_dragging(client):
    page = client.get("/layout/").text
    # Every block has the button, and the list names every shelf with how full it is.
    assert page.count("data-send ") == 3 and 'data-send-to="3"' in page and 'data-send-to="0"' in page

    # Chet Baker's block goes from shelf a to the end of shelf b, behind what stands there.
    sent = client.post("/layout/send", json={"albums": [1, 2], "shelf": 2})

    assert sent.status_code == 200
    assert sent.get_json()["shelves"] == {
        "1": {"albums": 1, "filled_cm": 0.5},
        "2": {"albums": 4, "filled_cm": 4.5},
    }
    shelf = _shelf_page(client, 2)
    assert shelf.index("Box") < shelf.index("Chet &middot; 1959") < shelf.index("Sings")
    assert "Chet &middot; 1959" not in _shelf_page(client, 1)
    assert "/restore" in client.get("/versions/").text

    # To the tray takes it off its shelf; an unknown shelf or album is refused.
    client.post("/layout/send", json={"albums": [1], "shelf": 0})
    assert "Chet" in client.get("/unplaced").text
    assert client.post("/layout/send", json={"albums": [1], "shelf": 99}).status_code == 409
    assert client.post("/layout/send", json={"albums": [99], "shelf": 1}).status_code == 409
    assert client.post("/layout/send", json={"albums": [], "shelf": 1}).status_code == 409
    assert client.post("/layout/send", json={"albums": ["x"], "shelf": 1}).status_code == 400


def test_sending_a_block_to_a_shelf_in_another_room_names_the_room_to_jump_to(client):
    client.post("/storage/cabinets/1", data={"name": "Kast", "location": "Living room"})
    client.post("/storage/cabinets/new", data={"name": "Case", "location": "Attic"})
    client.post("/storage/cabinets/2/shelves/new", data={"name": "x", "width_cm": "5", "type": "",
                                                         "layer": ""})
    page = client.get("/layout/").text
    # The list covers the shelves of every room, each with the tab it is on.
    assert 'data-url="/layout/?room=Attic"' in page and "Case &middot; Attic" in page

    sent = client.post("/layout/send", json={"albums": [3], "shelf": 4})

    assert sent.get_json()["room"] == "Attic"
    assert 'data-albums="3"' in client.get("/layout/?room=Attic").text


def test_go_to_cabinet_leads_to_the_cabinet_on_the_tab_of_its_room(client):
    client.post("/storage/cabinets/1", data={"name": "Kast", "location": "Living room"})
    client.post("/storage/cabinets/new", data={"name": "Case", "location": "Attic"})
    client.post("/storage/cabinets/2/shelves/new", data={"name": "x", "width_cm": "5", "type": "",
                                                         "layer": ""})
    page = client.get("/layout/").text
    # The list names cabinets, not addresses: the server makes the address.
    assert 'action="/layout/go"' in page and '<option value="2">Case &middot; Attic</option>' in page

    assert client.get("/layout/go?to=2").headers["Location"] == "/layout/?room=Attic#cabinet-2"
    assert client.get("/layout/go?to=tray&room=Attic").headers["Location"] == "/layout/?room=Attic#tray"
    client.post("/proposal/generate", data={"order": "strict"})
    assert client.get("/layout/go?to=1&layout=proposal").headers["Location"] == (
        "/layout/?layout=proposal&room=Living+room#cabinet-1"
    )
    # Anything else stays on the page it came from.
    for to in ("99", "javascript:alert(1)", "https://elsewhere.example/"):
        assert client.get("/layout/go", query_string={"to": to, "room": "Attic"}).headers["Location"] == "/layout/?room=Attic"


def test_sending_a_block_in_the_proposal_leaves_the_shelves_alone(client):
    client.post("/proposal/generate", data={"order": "strict"})
    before = _shelf_page(client, 1)

    sent = client.post("/layout/send?layout=proposal", json={"albums": [3], "shelf": 3})

    assert sent.status_code == 200
    assert _shelf_page(client, 1) == before
    assert "Moanin" in client.get("/browse?layout=proposal&shelf=3").text


def test_a_proposal_keeps_room_on_each_shelf_and_says_what_carrying_it_out_takes(client):
    form = {"base_width_cm": "0.5", "surcharge_180_gram_cm": "0.15", "surcharge_gatefold_cm": "0.2"}
    bad = client.post("/settings/", data={**form, "shelf_room_percent": "80"})
    assert bad.status_code == 400 and "from 0 to 50" in bad.text
    assert client.post("/settings/", data={**form, "table_records": "0"}).status_code == 400
    client.post("/settings/", data={**form, "shelf_room_percent": "0", "table_records": "2"})

    client.post("/proposal/generate", data={"order": "strict"})
    page = client.get("/proposal/").text

    moved = int(re.search(r'ss-stat-number">(\d+)</div><div class="ss-stat-label">go to another shelf', page).group(1))
    assert f"&asymp; {-(-moved // 2)}</div>" in page and "rounds of a table full (2 records)" in page
    assert "keeps 0% of its width free" in page


def _per_shelf(client):
    """What the proposal says of each shelf: the text of its line, and of its lists when it has them."""
    page = client.get("/proposal/").text
    rows = re.findall(r'<tr class="ss-moves-row">(.*?)</tr>', page, flags=re.S)
    return [" ".join(re.sub(r"<[^>]+>", " ", row).replace("&middot;", "·").replace("&mdash;", "—").split()) for row in rows]


def test_a_proposal_says_per_shelf_which_albums_come_and_leave(client):
    _add_new_artist(client)
    client.post("/artists/4", data={"start_year": "2020", "cluster_id": "2"})
    client.post("/proposal/generate", data={"order": "strict"})

    a, b, c = _per_shelf(client)

    # Kept as it was: a line without a list to open.
    assert a == "3 stay"
    # The box set (3 cm) fits nowhere; the purchase had no place yet.
    assert "The Stooges — Box does not fit" in b and "1 leaves" in b
    assert "New Band — Debut without a place now" in b + c
    assert "together ≈" not in client.get("/proposal/").text
    assert "No shelf had room left for 1 album: ≈ 3.0 cm wide." in client.get("/proposal/").text

    client.post("/albums/5/width", data={"width_cm": "4"})
    assert "for 1 album: 4.0 cm wide." in client.get("/proposal/").text


def test_the_moves_follow_a_proposal_adjusted_by_hand(client):
    client.post("/proposal/generate", data={"order": "strict"})
    client.post("/layout/move?layout=proposal", json={"shelves": {"1": [3, 2], "2": [4, 1]}})

    a, b, _c = _per_shelf(client)

    assert a.startswith("2 stay · 0 come · 1 leaves") and "Chet Baker — Chet to Kast › b" in a
    assert b.startswith("1 stays · 1 comes · 1 leaves") and "Chet Baker — Chet from Kast › a" in b


def test_albums_a_location_rule_keeps_out_are_counted_apart(client):
    client.post("/storage/cabinets/new", data={"name": "Extern"})
    client.post("/storage/cabinets/2/shelves/new", data={"name": "x", "width_cm": "0.5", "type": "", "layer": ""})
    client.post("/rules/new", data={"target_type": "artist", "target": "Chet Baker", "cabinet_id": "2"})
    client.post("/proposal/generate", data={"order": "strict"})

    page = client.get("/proposal/").text

    assert "Do not fit (2)" in page
    assert "No shelf had room left for 1 album: ≈ 3.0 cm wide." in page
    assert "A location rule binds 1 album to Extern, where no shelf had room left for it: ≈ 0.5 cm wide." in page


def _ticked(client):
    page = client.get("/proposal/").text
    return re.findall(r'name="order" id="order-(\w+)" value="\w+" checked', page)


def test_strict_or_calm_is_chosen_each_time_and_the_last_choice_is_offered(client):
    assert _ticked(client) == ["strict"]

    # Without the choice no proposal is made.
    assert client.post("/proposal/generate").headers["Location"] == "/proposal/#make"
    assert "This is a" not in client.get("/proposal/").text

    client.post("/proposal/generate", data={"order": "calm"})
    assert "This is a calm proposal" in client.get("/proposal/").text and _ticked(client) == ["calm"]

    # Offered again after discarding, and not lost when the settings are saved.
    client.post("/proposal/discard")
    client.post("/settings/", data={"base_width_cm": "0.5", "surcharge_180_gram_cm": "0", "surcharge_gatefold_cm": "0"})
    assert _ticked(client) == ["calm"]

    client.post("/proposal/generate", data={"order": "strict"})
    assert "This is a strict proposal" in client.get("/proposal/").text and _ticked(client) == ["strict"]


def _proposed(client):
    """The proposal as the first letters of its albums, for shelves a and b and the one added."""
    letters = dict(zip((1, 2, 3, 4, 5), "CSMFB", strict=True))
    placed = JsonStore(client.application.config["DATA_DIR"]).load(ProposedPlacement)
    return ["".join(sorted(letters[p.album_id] for p in placed if p.shelf_id == shelf)) for shelf in (1, 2, 4)]


def test_a_calm_proposal_leaves_an_album_in_its_cabinet_and_a_drag_does_too(client):
    client.post("/storage/cabinets/new", data={"name": "Extern"})
    client.post("/storage/cabinets/2/shelves/new", data={"name": "x", "width_cm": "5", "type": "", "layer": ""})
    # Sings stands apart from Chet Baker's other album, in the other cabinet.
    client.post("/layout/move", json={"shelves": {"1": [1, 3], "4": [2]}})

    client.post("/proposal/generate", data={"order": "strict"})
    assert _proposed(client)[0] == "CMS"

    client.post("/proposal/generate", data={"order": "calm"})
    # The box set fits on no shelf of its own cabinet, and goes where there is room.
    assert _proposed(client) == ["CM", "F", "BS"]

    # A rule goes before staying put; it binds the other two to where Sings stands.
    client.post("/rules/new", data={"target_type": "artist", "target": "Chet Baker", "cabinet_id": "2"})
    client.post("/proposal/generate", data={"order": "calm"})
    assert _proposed(client) == ["M", "F", "BCS"]

    # Dragging within one cabinet takes nothing out of the other, though it has room.
    client.post("/layout/drag?layout=proposal", json={"albums": [4], "shelf": 1, "following": [3]})
    a, b, x = _proposed(client)
    assert set(a + b) == {"M", "F"} and x == "BCS"


def test_an_albums_original_year_is_set_on_its_manage_tab(client):
    store = JsonStore(client.application.config["DATA_DIR"])

    def year():
        album = next(album for album in store.load(Album) if album.id == 5)
        return album.original_release_year, album.original_year_confirmed

    before = year()
    for wrong in ("nineteen", "69", "²", "9999"):
        page = client.post("/albums/5/year", data={"original_year": wrong}, follow_redirects=True).text
        assert "has to be a year" in page and year() == before

    page = client.post("/albums/5/year", data={"original_year": " 1969 "}, follow_redirects=True).text
    assert 'value="1969"' in page and "Confirmed by hand" in page and year() == (1969, True)
    assert "confirmed by hand" in client.get("/albums/5").text

    client.post("/albums/5/year", data={"original_year": ""})
    assert year() == (None, False)


def test_the_screens_leave_out_the_number_discogs_puts_behind_a_name(client):
    store = JsonStore(client.application.config["DATA_DIR"])
    artists = store.load(Artist)
    named = {artist.id: artist.name for artist in artists}
    for artist in artists:
        artist.name += " (2)"
    store.save(Artist, artists)
    client.post("/proposal/generate", data={"order": "strict"})

    pages = ["/browse?shelf=1", "/artists/?show=attention", "/families/", "/rules/", "/layout/", "/proposal/",
             "/albums/widths", "/move/?q=" + named[1], "/connections/", "/statistics/", "/dashboard/",
             "/artists/1", "/artists/1?tab=manage", "/albums/1", "/albums/1?tab=manage"]
    for page in pages:
        answer = client.get(page)
        assert answer.status_code == 200 and not any(f"{name} (2)" in answer.text for name in named.values()), page
    assert named[1] in client.get("/artists/1").text
    # Both names find the artist.
    for typed in (named[1], f"{named[1]} (2)"):
        assert "/artists/1" in client.get("/artists/", query_string={"q": typed}).text
        assert 'href="/albums/1"' in client.get("/browse", query_string={"q": typed}).text

    # Another artist of that name: then the number tells them apart.
    store.save(Artist, [*artists, Artist(99, named[1])])
    assert f"{named[1]} (2)" in client.get("/artists/1").text
