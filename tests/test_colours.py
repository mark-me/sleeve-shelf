"""Tests for the colours: text that can be read in both themes, and a cluster that keeps its colour."""

import colorsys
import re
from pathlib import Path

import pytest

import sleeve_shelf
from sleeve_shelf.web.app import create_app
from sleeve_shelf.web.cluster_colours import colour_at
from sleeve_shelf.web.pwa import MENU_COLOURS

STATIC = Path(sleeve_shelf.__file__).parent / "web" / "static"
CSS = re.sub(r"/\*.*?\*/", "", (STATIC / "app.css").read_text(encoding="utf-8"), flags=re.DOTALL)
# The accepted minimum for text (WCAG 2, level AA).
READABLE = 4.5

# Text and what is behind it, from the front to the back; what lets through shows what is behind.
PAIRS = [
    *((text, back) for text in ("text", "muted", "link", "danger") for back in ("bg", "surface")),
    *((text, "chip", back) for text in ("text", "link", "chip-text") for back in ("bg", "surface")),
    ("muted", "chip", "surface"),
    ("on-accent", "accent"),
    ("on-link", "link"),
    ("on-danger", "danger"),
    ("on-primary", "primary"),
    ("sidebar-text", "sidebar"),
    ("sidebar-text", "sidebar-hover", "sidebar"),
    ("sidebar-quiet", "sidebar"),
    ("sidebar-text", "sidebar-field", "sidebar"),
    ("sidebar-quiet", "sidebar-field", "sidebar"),
    ("on-active", "active"),
    ("on-count", "count"),
    ("on-active-count", "active-count"),
]


def _rgba(value: str) -> tuple[float, ...]:
    """A colour as the stylesheets write it: red, green, blue and how much it covers, from 0 to 1."""
    if value.startswith("#"):
        digits = value[1:] if len(value) == 7 else "".join(digit * 2 for digit in value[1:])
        return (*(int(digits[at : at + 2], 16) / 255 for at in (0, 2, 4)), 1.0)
    numbers = [float(number) for number in re.findall(r"[\d.]+", value)]
    if value.startswith("hsl"):
        hue, saturation, lightness = numbers
        return (*colorsys.hls_to_rgb(hue / 360, lightness / 100, saturation / 100), 1.0)
    return (*(part / 255 for part in numbers[:3]), numbers[3])


def _over(front: tuple[float, ...], back: tuple[float, ...], covers: float | None = None) -> tuple[float, ...]:
    covers = front[3] if covers is None else covers
    return (*(a * covers + b * (1 - covers) for a, b in zip(front[:3], back[:3], strict=True)), 1.0)


def _luminance(colour: tuple[float, ...]) -> float:
    linear = [part / 12.92 if part <= 0.04045 else ((part + 0.055) / 1.055) ** 2.4 for part in colour[:3]]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def _contrast(text: tuple[float, ...], back: tuple[float, ...]) -> float:
    dark, light = sorted((_luminance(_over(text, back)), _luminance(back)))
    return (light + 0.05) / (dark + 0.05)


def _palette(theme: str) -> dict[str, tuple[float, ...]]:
    """The colours of a theme; the dark one keeps those of the light one it does not name."""
    light, dark = (
        dict(re.findall(r"--ss-([\w-]+):\s*(#\w+|rgba\([^)]*\))", CSS.split(start, 1)[1].split("}", 1)[0]))
        for start in ('[data-bs-theme="light"] {', '[data-bs-theme="dark"] {')
    )
    return {name: _rgba(value) for name, value in (light if theme == "light" else light | dark).items()}


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("pair", PAIRS, ids="-on-".join)
def test_text_can_be_read_on_what_is_behind_it(theme, pair):
    colours = _palette(theme)
    text, *behind = (colours[name] for name in pair)
    back = behind.pop()
    while behind:
        back = _over(behind.pop(), back)
    assert _contrast(text, back) >= READABLE


@pytest.mark.parametrize("theme", ["light", "dark"])
def test_the_name_of_a_cluster_can_be_read_on_its_colour(theme):
    colours = _palette(theme)
    tints = [int(tint) / 100 for tint in re.findall(r"color-mix\(in srgb, var\(--cluster\) (\d+)%", CSS)]
    assert len(tints) == 2
    for index in range(120):
        cluster = colour_at(index)
        assert _contrast(_rgba(cluster.text), _rgba(cluster.colour)) >= READABLE, index
        for tint in tints:
            back = _over(_rgba(cluster.colour), colours["surface"], tint)
            assert _contrast(colours["text"], back) >= READABLE, index


def test_colours_come_from_the_palette_and_orange_is_never_text():
    rules = CSS.split("body {", 1)[1]
    for sheet in (rules, (STATIC / "connections.css").read_text(encoding="utf-8")):
        assert not re.search(r"(?<![\w-])color:\s*var\(--ss-(?:accent|bar)\)", sheet)
    # A colour written in a rule itself would not be checked above; the menu button's lines are.
    written = re.findall(r"(?<![\w-])color:\s*(#\w+|rgba?\([^)]*\))", rules)
    assert written == ["#F3EFE7"]
    for theme in ("light", "dark"):
        colours = _palette(theme)
        assert _contrast(_rgba(written[0]), _over(colours["sidebar-button"], colours["sidebar"])) >= READABLE


def test_the_browser_s_bar_and_the_installed_app_have_the_colour_of_the_menu(tmp_path):
    for theme in ("light", "dark"):
        assert _rgba(MENU_COLOURS[theme]) == _palette(theme)["sidebar"]
    client = create_app(tmp_path / "data").test_client()
    page = client.get("/setup/").text
    assert f'<meta name="theme-color" content="{MENU_COLOURS["light"]}"' in page
    assert f'data-dark="{MENU_COLOURS["dark"]}"' in page
    assert client.get("/manifest.webmanifest").get_json()["theme_color"] == MENU_COLOURS["light"]
