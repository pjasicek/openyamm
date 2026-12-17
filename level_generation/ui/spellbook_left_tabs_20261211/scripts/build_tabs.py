"""Builds the spellbook's left-column tabs (Arcane, Summoning) and the Summoning tab's right-facing art.

The left column sits on the left page's edge strip (the book's left 38 px at 1x, from the top down to the book's
buttons). Its tabs are the original tab mirrored (the rounded end to the left, onto the strip; the flat side against
the page), with the emblem coin pasted back unmirrored (a symbol and its light read as drawn), cut to the coin plus a
few pixels of the flat side and scaled to 80 x 70 (40 x 35 in the 640 x 480 book), so the coin stays about 34 px.

Summoning's emblem (a beast's paw in a summoning circle) comes from the Codex masters in masters/ (CODEX_BRIEF.md),
pasted into the clean tab frames as the Arcane tab was (the MAW class spellbook study's build_tab).

Outputs:
- runtime_x2/: stard_l, staru_l, stsmd_l, stsmu_l (left column), stsmd, stsmu (right-facing Summoning), x2 icon names
- previews/: tabs_real_size.png (every tab at 1x and 2x beside the originals), book_every_school.png (the book at 1x
  and 2x with every tab where the engine puts them)

python3 -I build_tabs.py
"""
import importlib.util
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

STUDY = Path(__file__).resolve().parents[1]
ROOT = STUDY.parents[2]
ICONS = ROOT / "assets_dev/engine/icons_x2"
MAW_SCRIPT = ROOT / "level_generation/ui/maw_class_spellbooks_20261108/scripts/build_mockup.py"
RUNTIME = STUDY / "runtime_x2"
PREVIEWS = STUDY / "previews"

spec = importlib.util.spec_from_file_location("maw_mockup", MAW_SCRIPT)
maw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(maw)
maw.MASTERS = STUDY / "masters"

# The left tab at x2: the mirrored tab cut at CUT_WIDTH (the coin and 3 px of the flat side), scaled to this size.
CUT_WIDTH = 88
LEFT_SIZE = (80, 70)
# The coin's outer radius (its dark rim included) beyond the painted disc tab_disc measures.
RIM = 5


def icon(name):
    return Image.open(ICONS / f"{name}.png").convert("RGBA")


def to_left(tab, disc):
    """The tab mirrored, its coin pasted back unmirrored, cut and scaled to the left column's size."""
    cx, cy, radius = disc
    outer = radius + RIM
    mirrored = tab.transpose(Image.FLIP_LEFT_RIGHT)
    mirrored_cx = tab.width - 1 - cx
    box = (int(round(cx - outer)), int(round(cy - outer)), int(round(cx + outer)) + 1, int(round(cy + outer)) + 1)
    coin = tab.crop(box)
    supersample = 4
    mask = Image.new("L", (coin.width * supersample, coin.height * supersample), 0)
    ImageDraw.Draw(mask).ellipse((supersample, supersample, coin.width * supersample - supersample,
                                  coin.height * supersample - supersample), fill=255)
    mask = mask.resize(coin.size, Image.LANCZOS)
    offset = (int(round(mirrored_cx - (cx - box[0]))), box[1])
    mirrored.paste(coin, offset, mask)
    return mirrored.crop((0, 0, CUT_WIDTH, tab.height)).resize(LEFT_SIZE, Image.LANCZOS)


def save(image, path):
    image.save(path)
    path.chmod(0o644)


def main():
    RUNTIME.mkdir(exist_ok=True)
    PREVIEWS.mkdir(exist_ok=True)
    clean_idle, selected_frame = maw.tab_images()
    disc = maw.tab_disc(selected_frame)
    print("emblem disc (x2): centre", disc[0], disc[1], "radius", disc[2])

    summoning = maw.build_tab("tab_summoning", clean_idle, selected_frame, disc)
    right = {"stsmd": summoning["d"], "stsmu": summoning["u"]}
    sources = {"stard": icon("stard"), "staru": icon("staru"), **right}
    left = {f"{name}_l": to_left(image, disc) for name, image in sources.items()}

    for name, image in {**right, **left}.items():
        save(image, RUNTIME / f"{name}.png")

    # Every tab at real size (1x) and at x2, the originals first.
    originals = ["stfd", "stfu", "stdd", "stdu", "stdrd", "stdru", "stard", "staru"]
    sheet = Image.new("RGBA", (60 + 110 * 7, 270), (74, 52, 34, 255))
    x = 10
    for name in originals[:6]:
        image = icon(name)
        sheet.alpha_composite(image, (x, 10))
        sheet.alpha_composite(image.resize((48, 39), Image.LANCZOS), (x, 200))
        x += 104
    for name in ["stard_l", "staru_l", "stsmd_l", "stsmu_l"]:
        image = left[name]
        sheet.alpha_composite(image, (x if name.startswith("star") else x + 90, 10 if "d_l" in name else 100))
        sheet.alpha_composite(image.resize((40, 35), Image.LANCZOS),
                              (x + (0 if name.startswith("star") else 90), 200 if "d_l" in name else 236))
    save(sheet, PREVIEWS / "tabs_real_size.png")

    # The book with every tab where the engine puts them (spellbookStandardTabs), Arcane's page open.
    book = icon("sbar000")
    right_tabs = ["stfd", "stad", "stwd", "sted", "stsd", "stmd", "stbd", "stld", "stdd", "stded", "stvd", "stdrd"]
    for place, name in enumerate(right_tabs):
        book.alpha_composite(icon(name), (1280 - 96, (2 + 39 * place) * 2))
    book.alpha_composite(left["staru_l"], (0, 2 * 2))
    book.alpha_composite(left["stsmd_l"], (0, (2 + 35) * 2))
    for name, y in (("stssu", 480 - 96 - 44), ("stxtu", 480 - 2 - 44), ("battle_orders_button", 480 - 142 - 44)):
        path = ICONS / f"{name}.png"
        if path.exists():
            book.alpha_composite(icon(name).resize((72, 88), Image.LANCZOS), (0, y * 2))
    save(book, PREVIEWS / "book_every_school_x2.png")
    save(book.resize((640, 480), Image.LANCZOS), PREVIEWS / "book_every_school_1x.png")
    save(book.crop((0, 0, 240, 640)).resize((480, 1280), Image.NEAREST), PREVIEWS / "book_left_strip_zoom.png")


if __name__ == "__main__":
    main()
