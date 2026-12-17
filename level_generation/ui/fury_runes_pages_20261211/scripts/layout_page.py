"""Places each page's three ability pictures so the gaps between them are even (Summoning's layout_page.py, cut to
three pictures).

A page of three abilities is laid out as the racial pages of four (Dark Elf, Vampire, Dragon): large pictures, the
Novice ability below the medallion on the left page, Expert and Master one above the other on the right page, so the
page reads Novice to Master. Each picture is sized to the same weight (between its painted area and its content box),
then moved at most TETHER from its cell's centre by simulated annealing; the score wants every clearance large (to the
other pictures and to the page's own ink: frame, corner ornaments, medallion, edges) and the empty patches small.
AREA gives the pictures about the racial pages' painted area (13 000-15 000 book units squared each).
Writes layout.json (per page: centre x, y and width, height in 640 x 480 book units) and previews/layout_check_<page>.png.
Pages named on the command line are laid out again; the other pages keep their entries in layout.json unchanged (the
Runes page was laid out again on its own when Thunder Bolt replaced Fire Rune, so the Fury page stayed as built).

python3 -I layout_page.py            every page
python3 -I layout_page.py runes      only the Runes page
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

STUDY = Path(__file__).resolve().parents[1]
ROOT = STUDY.parents[2]
SUMMONING = ROOT / "level_generation/ui/summoning_school_20261211/scripts/layout_page.py"
MASTERS = STUDY / "masters"

spec = importlib.util.spec_from_file_location("summoning_layout", SUMMONING)
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
base.MASTERS = MASTERS
base.STUDY = STUDY

AREA = 24000
ROUNDS = 2500
SEED = 7
base.TETHER = 30
PAGES = {"fury": ["fu_01_cleave", "fu_02_second_wind", "fu_03_frenzy"],
         "runes": ["ru_03_thunder_rune", "ru_04_thunder_bolt", "ru_02_thunderclap"]}


def starts():
    """Novice below the medallion on the left page, Expert and Master on the right page's upper and lower halves."""
    (left_a, left_b), (right_a, right_b) = base.PAGES
    top, bottom = base.TOP, base.BOTTOM
    return [((left_a + left_b) / 2 + 6, 305), ((right_a + right_b) / 2, top + (bottom - top) * 0.25),
            ((right_a + right_b) / 2, top + (bottom - top) * 0.75)]


def obstacles(page_name):
    """The page's own ink, off-parchment and the medallion, as Summoning's obstacles() measures them on its page."""
    page = Image.open(STUDY / "mockup" / f"page_{page_name}.webp").convert("RGB").resize((320, 240), Image.LANCZOS)
    lum = np.asarray(page).astype(np.float64) @ np.array([0.299, 0.587, 0.114])
    local = ndimage.median_filter(lum, size=25)
    ink = ndimage.binary_opening(lum < local - 18, iterations=1)
    parchment = np.zeros_like(ink)
    for left, right in base.PAGES:
        parchment[base.TOP // base.CELL:base.BOTTOM // base.CELL, left // base.CELL:right // base.CELL] = True
    yy, xx = np.mgrid[0:ink.shape[0], 0:ink.shape[1]]
    medallion = (xx * base.CELL - 112.5) ** 2 + (yy * base.CELL - 93) ** 2 < 55 ** 2
    return ink | ~parchment | medallion


def main():
    chosen = sys.argv[1:] or list(PAGES)
    layout_path = STUDY / "layout.json"
    old = json.loads(layout_path.read_text()) if layout_path.exists() else {}
    layout = {stem: old[stem] for page_name, stems in PAGES.items() if page_name not in chosen
              for stem in stems if stem in old}
    for page_name in chosen:
        stems = PAGES[page_name]
        ink = obstacles(page_name)
        rng = np.random.default_rng(SEED)
        positions, widths, values, gap = base.optimise(stems, starts(), AREA, ink, rng, rounds=ROUNDS)
        print(f"{page_name}: clearance smallest {min(values):.1f}, mean {np.mean(values):.1f}; empty gap {gap:.1f}")
        preview = Image.open(STUDY / "mockup" / f"page_{page_name}.webp").convert("RGBA")
        draw = ImageDraw.Draw(preview)
        for stem, (cx, cy), width, value in zip(stems, positions, widths, values):
            _, height = base.picture_mask(stem, width)
            item = {"x": round(cx * base.CELL, 1), "y": round(cy * base.CELL, 1), "w": round(width, 1),
                    "h": round(height, 1), "clearance": round(value, 1)}
            layout[stem] = item
            image = Image.open(MASTERS / f"{stem}.png").convert("RGBA").resize(
                (round(item["w"] * 2), round(item["h"] * 2)), Image.LANCZOS)
            preview.alpha_composite(image, (round(item["x"] * 2 - image.width / 2),
                                            round(item["y"] * 2 - image.height / 2)))
            draw.text((item["x"] * 2, item["y"] * 2), f"{item['clearance']}", fill=(0, 0, 255, 255))
        preview.convert("RGB").save(STUDY / "previews" / f"layout_check_{page_name}.png")
    layout_path.write_text(json.dumps(layout, indent=1))
    print("layout.json written")


if __name__ == "__main__":
    main()
