"""Builds the Arcane spellbook page from the Codex masters: page, tab, and the eleven spell pictures in their normal
(sepia) and highlighted states.

The page and tab helpers (clean page, medallion, banner, sepia ramp, tab frames) come from the MAW class spellbook
study. Each spell's centre and size come from layout.json (scripts/layout_page.py, which spreads the pictures so
the gaps between them are even; it starts from the Fire page's slots). page.json carries the centres for the engine's
spell elements.

Outputs:
- mockup/: page_arcane.webp, tab_arcane_d/u.png, spell_<n>_a/b.webp, original tabs, page.json (for index.html)
- runtime_x2/: sbar000.png, sbarNNa/b.png, stard/staru.png (x2 icon names, ready for icons_x2)
- previews/: arcane_page_normal.png, arcane_page_highlighted.png

python3 -I build_page.py
"""
import importlib.util
import json
from pathlib import Path

from PIL import Image

STUDY = Path(__file__).resolve().parents[1]
ROOT = STUDY.parents[2]
MAW_SCRIPT = ROOT / "level_generation/ui/maw_class_spellbooks_20261108/scripts/build_mockup.py"
MASTERS = STUDY / "masters"
OUT = STUDY / "mockup"
RUNTIME = STUDY / "runtime_x2"
PREVIEWS = STUDY / "previews"

spec = importlib.util.spec_from_file_location("maw_mockup", MAW_SCRIPT)
maw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(maw)
maw.MASTERS = MASTERS

# (master stem, name, mastery, SP Standard, SP MAW, one-line description)
SPELLS = [
    ("ar_01_magic_arrow", "Magic Arrow", "Novice", "2/2/1/0", "2/2/1/0",
     "A quick bolt of pure force: 2 + 1-2 damage per skill point."),
    ("ar_02_force_wave", "Force Wave", "Novice", "3", "4",
     "A 90 degree cone 4 m deep pushes monsters back 2-5 m and staggers them for half a second."),
    ("ar_03_silence", "Silence", "Novice", "3", "5",
     "The target cannot cast spells or shoot elemental missiles; arrows and thrown weapons still fly."),
    ("ar_04_arcane_mark", "Arcane Mark", "Novice", "4", "6",
     "The target takes 10/15/20/25 % more damage from spells."),
    ("ar_05_spell_reaver", "Spell Reaver", "Expert", "10", "15",
     "Shards burst over a 3/4/5 m area: 2 + 1-2 per point, and the struck lose half their resistances."),
    ("ar_06_arcane_missiles", "Arcane Missiles", "Expert", "5 per missile", "7 per missile",
     "A volley of 3/5/7 homing missiles, 2 + 1-4 damage per point each."),
    ("ar_07_warding_rune", "Warding Rune", "Expert", "10", "15",
     "A rune on the ground bursts when a monster steps on it."),
    ("ar_08_power_draw", "Power Draw", "Master", "15", "22",
     "10 + 1-6 per point; the first draw from each monster gives spell points back (at most 30)."),
    ("ar_09_arcane_cage", "Arcane Cage", "Master", "20", "30",
     "Bars of force cage every monster in the area; holds wear off sooner when repeated."),
    ("ar_10_mana_storm", "Mana Storm", "Grandmaster", "30", "50",
     "A storm cone ahead of the caster: 10 + 1-5 per point to everything in it."),
    ("ar_11_time_stop", "Time Stop", "Grandmaster", "50", "60",
     "Time halts for all but the party: 3 s + 0.2 s per point (at most 10 s), 1 + skill/10 casts a day (at most 3)."),
]

# The Arcane tab sits under the Dark tab in this mockup (slot 10 of the column).
TAB_SLOT = 9


def main():
    for folder in (OUT, RUNTIME, PREVIEWS):
        folder.mkdir(exist_ok=True)
    base, stack = maw.clean_page()
    page = maw.medallion_page(base, "med_arcane", "Arcane", maw.disc_tone_pixels(stack))
    page.save(OUT / "page_arcane.webp", quality=90)
    page.save(RUNTIME / "sbar000.png")

    clean_idle, selected_frame = maw.tab_images()
    tabs = maw.build_tab("tab_arcane", clean_idle, selected_frame, maw.tab_disc(selected_frame))
    for state, image in tabs.items():
        image.save(OUT / f"tab_arcane_{state}.png")
        image.save(RUNTIME / f"star{state}.png")
    original_tabs = []
    for school in maw.SCHOOL_PAGES:
        button = maw.ELEMENTS[f"SpellbookSchoolButton{school}"]
        for state, key in (("d", "default"), ("u", "pressed")):
            maw.load_icon(button["asset"][key]).save(OUT / f"tab_{school.lower()}_{state}.png")
        original_tabs.append({"school": school, "y": button["offset_y"], "d": f"tab_{school.lower()}_d.png",
                              "u": f"tab_{school.lower()}_u.png"})

    ramp = maw.original_sepia_ramp()
    layout = json.loads((STUDY / "layout.json").read_text())
    spells = []
    for index, (stem, name, mastery, sp, sp_maw, note) in enumerate(SPELLS):
        place = layout[stem]
        highlighted = Image.open(MASTERS / f"{stem}.png").convert("RGBA")
        normal = maw.sepia_state(highlighted, ramp)
        box_w, box_h = round(place["w"] * 2), round(place["h"] * 2)
        normal = maw.fit(normal, box_w, box_h)
        highlighted = maw.fit(highlighted, box_w, box_h)
        number = index + 1
        normal.save(OUT / f"spell_{number}_b.webp", quality=88)
        highlighted.save(OUT / f"spell_{number}_a.webp", quality=88)
        normal.save(RUNTIME / f"sbar{number:02d}b.png")
        highlighted.save(RUNTIME / f"sbar{number:02d}a.png")
        spells.append({"id": number, "name": name, "mastery": mastery, "sp": sp, "sp_maw": sp_maw, "note": note,
                       "x": place["x"], "y": place["y"],
                       "w": normal.width / 2, "h": normal.height / 2,
                       "b": f"spell_{number}_b.webp", "a": f"spell_{number}_a.webp"})

    data = {"page": "page_arcane.webp", "tab_d": "tab_arcane_d.png", "tab_u": "tab_arcane_u.png",
            "tab_y": 2 + TAB_SLOT * 39, "tabs": original_tabs, "spells": spells}
    (OUT / "page.json").write_text(json.dumps(data, indent=1))

    for state in ("b", "a"):
        canvas = page.copy()
        for spell in spells:
            image = Image.open(OUT / spell[state]).convert("RGBA")
            corner = (int(spell["x"] * 2 - image.width / 2), int(spell["y"] * 2 - image.height / 2))
            canvas.alpha_composite(image, corner)
        for tab in original_tabs:
            image = Image.open(OUT / tab["d"]).convert("RGBA")
            canvas.alpha_composite(image, (1280 - image.width, tab["y"] * 2))
        image = tabs["u"]
        canvas.alpha_composite(image, (1280 - image.width, data["tab_y"] * 2))
        label = "normal" if state == "b" else "highlighted"
        canvas.convert("RGB").save(PREVIEWS / f"arcane_page_{label}.png")
    print("ok")


if __name__ == "__main__":
    main()
