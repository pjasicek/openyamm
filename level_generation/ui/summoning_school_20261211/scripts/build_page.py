"""Builds the Summoning spellbook page from the Codex masters: the page (medallion with "SUMMONING" on its banner)
and the eleven spell pictures in their normal (sepia) and highlighted states. Adapted from the Arcane school's
build_page.py; the tab art is the Summoning tab from level_generation/ui/spellbook_left_tabs_20261211 (kept).

The page helpers (clean page, medallion, banner, sepia ramp) come from the MAW class spellbook study. Each spell's
centre and size come from layout.json (scripts/layout_page.py). page.json carries the centres for the engine's spell
elements and the viewer.

Outputs:
- mockup/: page_summoning.webp, spell_<n>_a/b.webp, the Summoner's tabs, page.json (for the viewer)
- runtime_x2/: sbsm000.png, sbsmNNa/b.png (x2 icon names, ready for icons_x2)
- previews/: summoning_page_normal.png, summoning_page_highlighted.png

python3 -I build_page.py
"""
import csv
import importlib.util
import json
from pathlib import Path

import numpy as np
from PIL import Image

STUDY = Path(__file__).resolve().parents[1]
ROOT = STUDY.parents[2]
MAW_SCRIPT = ROOT / "level_generation/ui/maw_class_spellbooks_20261108/scripts/build_mockup.py"
SPELL_TEXT = ROOT / "assets_dev/engine/layers/summoner/english/spells.append.txt"
MASTERS = STUDY / "masters"
OUT = STUDY / "mockup"
RUNTIME = STUDY / "runtime_x2"
PREVIEWS = STUDY / "previews"

spec = importlib.util.spec_from_file_location("maw_mockup", MAW_SCRIPT)
maw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(maw)
maw.MASTERS = MASTERS

# (master stem, spell id, mastery) in page order; names and descriptions come from the Summoner layer's spell text.
SPELLS = [
    ("sm_01_summon_beast", 144, "Novice"),
    ("sm_02_ward_ally", 145, "Novice"),
    ("sm_03_mend_ally", 146, "Novice"),
    ("sm_04_summon_fiend", 147, "Expert"),
    ("sm_05_empower_ally", 148, "Expert"),
    ("sm_06_swap", 149, "Expert"),
    ("sm_07_spirit_link", 150, "Master"),
    ("sm_08_bulwark", 151, "Master"),
    ("sm_09_sacrifice_ally", 152, "Master"),
    ("sm_10_conjure_swarm", 153, "Master"),
    ("sm_11_greater_summoning", 154, "Grandmaster"),
]
# A Summoner's book: Fire to Earth in the right column, Summoning alone at the top of the left column.
RIGHT_TABS = ["Fire", "Air", "Water", "Earth"]


def sepia_state(highlighted, ramp):
    """The normal (sepia) state: the picture's luminance on the originals' sepia ramp, the large green rune kept in
    its colour as on the original pages. The MAW helper's narrow green test (made to tone poison glows) missed the
    brighter runes here, so half the captions stayed green; this page has no green magic, so every clearly green
    pixel is rune ink."""
    rgba = np.asarray(highlighted).astype(np.float64)
    rgb = rgba[..., :3]
    lum = rgb @ np.array([0.299, 0.587, 0.114])
    toned = maw.sepia_state(highlighted, ramp)
    toned = np.asarray(toned).astype(np.float64)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    green_rune = (g > r * 1.12) & (g > b * 1.05) & (lum < 170) & (lum > 15)
    toned[green_rune, :3] = rgb[green_rune]
    return Image.fromarray(toned.astype(np.uint8))


def spell_text():
    rows = {}
    with SPELL_TEXT.open(newline="") as handle:
        for row in csv.reader(handle, delimiter="\t"):
            if row and row[0].isdigit():
                rows[int(row[0])] = {"name": row[2], "note": row[5].strip('"')}
    return rows


def main():
    for folder in (OUT, RUNTIME, PREVIEWS):
        folder.mkdir(exist_ok=True)
    base, stack = maw.clean_page()
    page = maw.medallion_page(base, "med_summoning", "Summoning", maw.disc_tone_pixels(stack))
    page.save(OUT / "page_summoning.webp", quality=90)
    page.save(RUNTIME / "sbsm000.png")
    if not (STUDY / "layout.json").exists():
        print("page written; no layout.json yet: run layout_page.py, then this script again")
        return

    tabs = []
    for school in RIGHT_TABS:
        button = maw.ELEMENTS[f"SpellbookSchoolButton{school}"]
        name = f"tab_{school.lower()}_d.png"
        maw.load_icon(button["asset"]["default"]).save(OUT / name)
        tabs.append({"school": school, "x": 592, "y": button["offset_y"], "w": 48, "h": 39, "file": name})
    left = maw.load_icon("stsmu_l")
    left.save(OUT / "tab_summoning_u_l.png")
    tabs.append({"school": "Summoning", "x": 0, "y": 2, "w": 40, "h": 35, "file": "tab_summoning_u_l.png"})

    ramp = maw.original_sepia_ramp()
    layout = json.loads((STUDY / "layout.json").read_text())
    text = spell_text()
    spells = []
    for index, (stem, spell_id, mastery) in enumerate(SPELLS):
        place = layout[stem]
        highlighted = Image.open(MASTERS / f"{stem}.png").convert("RGBA")
        normal = sepia_state(highlighted, ramp)
        box_w, box_h = round(place["w"] * 2), round(place["h"] * 2)
        normal = maw.fit(normal, box_w, box_h)
        highlighted = maw.fit(highlighted, box_w, box_h)
        number = index + 1
        normal.save(OUT / f"spell_{number}_b.webp", quality=88)
        highlighted.save(OUT / f"spell_{number}_a.webp", quality=88)
        normal.save(RUNTIME / f"sbsm{number:02d}b.png")
        highlighted.save(RUNTIME / f"sbsm{number:02d}a.png")
        spells.append({"id": number, "spell_id": spell_id, "stem": stem, "name": text[spell_id]["name"],
                       "mastery": mastery, "note": text[spell_id]["note"],
                       "x": place["x"], "y": place["y"], "w": normal.width / 2, "h": normal.height / 2,
                       "b": f"spell_{number}_b.webp", "a": f"spell_{number}_a.webp"})

    data = {"page": "page_summoning.webp", "tabs": tabs, "spells": spells}
    (OUT / "page.json").write_text(json.dumps(data, indent=1))

    for state in ("b", "a"):
        canvas = page.copy()
        for spell in spells:
            image = Image.open(OUT / spell[state]).convert("RGBA")
            corner = (int(spell["x"] * 2 - image.width / 2), int(spell["y"] * 2 - image.height / 2))
            canvas.alpha_composite(image, corner)
        for tab in tabs:
            image = Image.open(OUT / tab["file"]).convert("RGBA")
            canvas.alpha_composite(image, (tab["x"] * 2, tab["y"] * 2))
        label = "normal" if state == "b" else "highlighted"
        canvas.convert("RGB").save(PREVIEWS / f"summoning_page_{label}.png")
    print("ok")


if __name__ == "__main__":
    main()
