"""Builds the Fury and Runes spellbook pages and their left-column tabs from the Codex masters.

Per page: the page (medallion with "FURY" or "RUNES" on its banner) and the three ability pictures in their normal
(sepia) and highlighted states; the tabs: the left-column tab (idle and selected) made as the Summoning tab was
(level_generation/ui/spellbook_left_tabs_20261211/scripts/build_tabs.py: the emblem pasted into the clean tab frames,
then mirrored with the coin pasted back unmirrored, cut and scaled to 80 x 70). Adapted from the Summoning page's
build_page.py; the page helpers (clean page, medallion, banner, sepia ramp, tab frames) come from the MAW class
spellbook study. Each picture's centre and size come from layout.json (scripts/layout_page.py).

Outputs:
- mockup/: page_<page>.webp, <page>_spell_<n>_a/b.webp, the tabs, <page>.json (for the viewer)
- runtime_x2/: sbfu000.png, sbfu0Na/b.png, sbru000.png, sbru0Na/b.png, stfud_l, stfuu_l, strud_l, struu_l
- previews/: <page>_page_normal.png, <page>_page_highlighted.png, tabs_real_size.png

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
TABS_SCRIPT = ROOT / "level_generation/ui/spellbook_left_tabs_20261211/scripts/build_tabs.py"
SPELL_TEXT = ROOT / "assets_dev/engine/layers/advanced_classes/english/spells.append.txt"
MASTERS = STUDY / "masters"
OUT = STUDY / "mockup"
RUNTIME = STUDY / "runtime_x2"
PREVIEWS = STUDY / "previews"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


maw = load("maw_mockup", MAW_SCRIPT)
maw.MASTERS = MASTERS
tabs_study = load("left_tabs", TABS_SCRIPT)

# Per page: banner word, runtime prefix, tab stem, and (master stem, spell id, mastery) in page order; names and
# descriptions come from the advanced_classes layer's spell text.
PAGES = {
    "fury": {"word": "Fury", "prefix": "sbfu", "tab": "stfu", "medallion": "med_fury",
             "spells": [("fu_01_cleave", 155, "Novice"), ("fu_02_second_wind", 156, "Expert"),
                        ("fu_03_frenzy", 157, "Master")]},
    "runes": {"word": "Runes", "prefix": "sbru", "tab": "stru", "medallion": "med_runes",
              # Thunder Bolt replaced Fire Rune (2026-12-11): Thunder Rune moved to Novice, Thunderclap to Master.
              "spells": [("ru_03_thunder_rune", 158, "Novice"), ("ru_04_thunder_bolt", 159, "Expert"),
                         ("ru_02_thunderclap", 160, "Master")]},
}
# Names of the masters, for the viewer's text: the note is the spell text row with that name, wherever it sits.
NAMES = {"ru_03_thunder_rune": "Thunder Rune", "ru_04_thunder_bolt": "Thunder Bolt", "ru_02_thunderclap": "Thunderclap"}


def sepia_state(highlighted, ramp):
    """The normal (sepia) state: the picture's luminance on the originals' sepia ramp, the large green rune of the
    caption kept in its colour as on the original pages. The Runes page's own light is teal, so only a clearly green
    ink (blue well below green) counts as rune ink; teal glows are toned like everything else."""
    rgba = np.asarray(highlighted).astype(np.float64)
    rgb = rgba[..., :3]
    lum = rgb @ np.array([0.299, 0.587, 0.114])
    toned = rgba.copy()
    toned[..., :3] = ramp[np.clip(lum, 0, 255).astype(int)]
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    green_rune = (g > r * 1.12) & (g > b * 1.6) & (lum < 115) & (lum > 15)
    toned[green_rune, :3] = rgb[green_rune]
    return Image.fromarray(toned.astype(np.uint8))


def spell_text():
    rows = {}
    with SPELL_TEXT.open(newline="") as handle:
        for row in csv.reader(handle, delimiter="\t"):
            if row and row[0].isdigit():
                rows[int(row[0])] = {"name": row[2], "note": row[5].strip('"') if len(row) > 5 else ""}
    return rows


def build_tabs():
    """The left-column tabs from the emblem masters (tab_<page>_d/u.png), as the Summoning tab was made."""
    clean_idle, selected_frame = maw.tab_images()
    disc = maw.tab_disc(selected_frame)
    made = {}
    for page, spec in PAGES.items():
        if not (MASTERS / f"tab_{page}_u.png").exists():
            print(f"no tab masters for {page} yet")
            continue
        tab = maw.build_tab(f"tab_{page}", clean_idle, selected_frame, disc)
        for state in ("d", "u"):
            image = tabs_study.to_left(tab[state], disc)
            name = f"{spec['tab']}{state}_l"
            image.save(RUNTIME / f"{name}.png")
            image.save(OUT / f"tab_{page}_{state}_l.png")
            made[name] = image
    # Real size, beside Summoning's and Arcane's left tabs.
    sheet = Image.new("RGBA", (40 + 100 * 4, 200), (74, 52, 34, 255))
    names = ["stard_l", "stsmd_l"] + [n for n in made if n.endswith("d_l")] + ["staru_l", "stsmu_l"] + \
        [n for n in made if n.endswith("u_l")]
    for index, name in enumerate(names):
        image = made.get(name) or maw.load_icon(name)
        column, row = index % 4, index // 4
        sheet.alpha_composite(image, (10 + column * 100, 10 + row * 90))
        sheet.alpha_composite(image.resize((40, 35), Image.LANCZOS), (10 + column * 100 + 82, 10 + row * 90 + 35))
    sheet.save(PREVIEWS / "tabs_real_size.png")


def build_page(page_name, spec, base, stack, ramp, layout, text):
    page = maw.medallion_page(base, spec["medallion"], spec["word"], maw.disc_tone_pixels(stack))
    page.save(OUT / f"page_{page_name}.webp", quality=90)
    page.save(RUNTIME / f"{spec['prefix']}000.png")
    if layout is None:
        return
    tab_file = f"tab_{page_name}_u_l.png"
    tabs = [{"school": spec["word"], "x": 0, "y": 2, "w": 40, "h": 35, "file": tab_file}] \
        if (OUT / tab_file).exists() else []
    spells = []
    for index, (stem, spell_id, mastery) in enumerate(spec["spells"]):
        place = layout[stem]
        highlighted = Image.open(MASTERS / f"{stem}.png").convert("RGBA")
        normal = sepia_state(highlighted, ramp)
        box_w, box_h = round(place["w"] * 2), round(place["h"] * 2)
        normal = maw.fit(normal, box_w, box_h)
        highlighted = maw.fit(highlighted, box_w, box_h)
        number = index + 1
        normal.save(OUT / f"{page_name}_spell_{number}_b.webp", quality=88)
        highlighted.save(OUT / f"{page_name}_spell_{number}_a.webp", quality=88)
        normal.save(RUNTIME / f"{spec['prefix']}{number:02d}b.png")
        highlighted.save(RUNTIME / f"{spec['prefix']}{number:02d}a.png")
        name = NAMES.get(stem, text[spell_id]["name"])
        note = next((row["note"] for row in text.values() if row["name"] == name), "")
        spells.append({"id": number, "spell_id": spell_id, "stem": stem, "name": name,
                       "mastery": mastery, "note": note,
                       "x": place["x"], "y": place["y"], "w": normal.width / 2, "h": normal.height / 2,
                       "b": f"{page_name}_spell_{number}_b.webp", "a": f"{page_name}_spell_{number}_a.webp"})
    data = {"page": f"page_{page_name}.webp", "tabs": tabs, "spells": spells}
    (OUT / f"{page_name}.json").write_text(json.dumps(data, indent=1))
    for state in ("b", "a"):
        canvas = page.copy()
        for spell in spells:
            image = Image.open(OUT / spell[state]).convert("RGBA")
            canvas.alpha_composite(image, (int(spell["x"] * 2 - image.width / 2),
                                           int(spell["y"] * 2 - image.height / 2)))
        for tab in tabs:
            canvas.alpha_composite(Image.open(OUT / tab["file"]).convert("RGBA"), (tab["x"] * 2, tab["y"] * 2))
        label = "normal" if state == "b" else "highlighted"
        canvas.convert("RGB").save(PREVIEWS / f"{page_name}_page_{label}.png")


def main():
    for folder in (OUT, RUNTIME, PREVIEWS):
        folder.mkdir(exist_ok=True)
    build_tabs()
    base, stack = maw.clean_page()
    ramp = maw.original_sepia_ramp()
    layout_path = STUDY / "layout.json"
    layout = json.loads(layout_path.read_text()) if layout_path.exists() else None
    text = spell_text()
    for page_name, spec in PAGES.items():
        build_page(page_name, spec, base, stack, ramp, layout, text)
    if layout is None:
        print("pages written; no layout.json yet: run layout_page.py, then this script again")
        return
    print("ok")


if __name__ == "__main__":
    main()
