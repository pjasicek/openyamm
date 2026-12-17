"""Builds the phase 6a review page, viewer/: the Fury and Runes pages (live, hover to light an ability), the in-game
captures at 16:9 and 4:3, the class pictures at their sizes beside the stand-ins they replace, the texts that name a
bar where SP stood, the masters and notes.

Inputs: the page study's mockup/ (build_page.py) and masters, the class picture study's runtime_x2/, this folder's
captures/ (scripts/capture/). viewer/index.html is scripts/viewer.template.html with the data inlined, so the page
also opens from disk.

python3 -I build_viewer.py
"""
import json
import shutil
from pathlib import Path

from PIL import Image

STUDY = Path(__file__).resolve().parents[1]
ROOT = STUDY.parents[2]
VIEWER = STUDY / "viewer"
PAGES = ROOT / "level_generation/ui/fury_runes_pages_20261211"
CLASSES = ROOT / "level_generation/ui/advanced_class_pictures_20261211"

CAPTION = {
    "01_fury_page": "Bjorn (Chieftain, Grandmaster Fury): the Fury page, its tab alone in the left strip",
    "02_fury_hover_cleave": "Pointer on Cleave (lit)",
    "03_fury_inspect_second_wind": "Right-click on Second Wind: the cost reads Rage 20-100 (Grandmaster), not SP",
    "04_runes_page": "Sigrun (Warlord, Grandmaster Runes): the Runes page",
    "05_runes_hover_thunder_rune": "Pointer on Thunder Rune (lit)",
    "06_runes_inspect_thunderclap": "Right-click on Thunderclap: Runic Power 100 (a full bar)",
    "07_fury_novice_page": "Hakon (Barbarian, Novice Fury): Cleave alone",
    "08_battle_orders": "Battle Orders: each member's tab shows rage or Runic Power in its colour (was \"no SP\"); "
                        "the orders' costs name the bar",
    "09_quick_reference": "Quick Reference: the SP row names the bar (Rage 60, Runic Power 35)",
    "10_potions_popup": "Potions: the second meter is Bjorn's rage (was \"no SP\")",
    "party_creation_choose_class": "Party creation, Choose Class: the new pictures in the grid",
    "party_creation_barbarian": "Choose Class with the Barbarian selected",
    "party_creation_jarl": "Choose Class with the Jarl selected",
    "party_creation_marksman": "Choose Class with the Marksman selected",
    "party_creation_marksman_slot": "The Marksman chosen: his picture beside the party slot and the class box",
}
RATIOS = {"1920x1080": "16:9 (1920 x 1080)", "1440x1080": "4:3 (1440 x 1080)"}

CLASS_INFO = [
    {"name": "Barbarian", "chosen": "barbarian_axes", "other": "barbarian_helm", "was": "knight",
     "why": "Two great battle-axes crossed: the two-handers in both hands, as his Fury tab. The horned helm read like "
            "the Minotaur's horns and the Death Knight's helm at 38 px."},
    {"name": "Jarl", "chosen": "jarl_mace", "other": "jarl_maces", "was": "knight",
     "why": "One flanged mace with teal glyphs (his Runic Power): apart from the Barbarian's crossed axes at 20 px."},
    {"name": "Marksman", "chosen": "marksman_target", "other": "marksman_quiver", "was": "archer",
     "why": "An arrow split by a second in the gold of a target: the ultimate archer, and the most distinct shape "
            "from the Archer's bow at every size."},
]

TEXTS = [
    {"place": "Battle Orders, each member's tab", "before": "\"no SP\"",
     "now": "the class bar (rage red, Runic Power teal) filled to its share, as the SP bar"},
    {"place": "Battle Orders, an ability's cost", "before": "\"30 Rage\" for Second Wind (its least)",
     "now": "\"30-100 Rage\" (whole-bar abilities show their range; Cleave \"15 Rage\", Thunderclap \"100 Runic Power\")"},
    {"place": "Quick Reference, the SP row", "before": "the bar's points in its colour, under \"SP\"",
     "now": "\"Rage 60\" / \"Runic Power 35\" in the bar's colour"},
    {"place": "Spell inspect (right-click a picture, or a solo bar slot)", "before": "\"SP Cost 0\"",
     "now": "the bar's name over its cost: \"Rage 15\", \"Rage 20-100\", \"Runic Power 100\""},
    {"place": "Solo bar slot", "before": "a \"0\" in mana blue", "now": "the bar's cost in the bar's colour, the slot "
     "veiled red while the bar cannot pay"},
    {"place": "Solo bar selector", "before": "\"Fury · 0 SP\"", "now": "\"Fury · 15 Rage\""},
    {"place": "Potions popup, second meter", "before": "\"no SP\"", "now": "the class bar and its points (no potion fills it)"},
    {"place": "Already right (phase 2)", "before": "", "now": "character sheet SP line, portrait popup, quick stats line, "
     "Adventurers' Inn; the aura journal's \"no spell points\" stays (auras hold spell points, which the bar classes "
     "do not have)"},
]

NOTES = [
    "Installed: sbfu000, sbfu01a/b-sbfu03a/b, sbru000, sbru01a/b-sbru03a/b and the left tabs stfud_l, stfuu_l, "
    "strud_l, struu_l in assets_dev/engine/icons_x2 (the 18 placeholders), the SpellbookPageFurySpell* and "
    "SpellbookPageRunesSpell* rects in assets_dev/engine/ui/gameplay/spellbook.yml, and barbarian.png, jarl.png, "
    "marksman.png in assets_dev/engine/hud_x2/menus/classes.",
    "Ability icons need no files of their own: every list draws the spellbook's lit picture "
    "(GameplayObsidianPainter::spellIcon), as Summoning's spells do.",
    "Page study: level_generation/ui/fury_runes_pages_20261211 (Codex batches, layout_page.py, build_page.py, "
    "install_runtime.py). Class pictures: level_generation/ui/advanced_class_pictures_20261211. Captures and this "
    "page: level_generation/ui/advanced_classes_presentation_20261211.",
    "No real letters or runes in any picture: six vignettes were regenerated by Codex for a letter-like glyph, and "
    "the Runes tab took three rounds (an X is the Futhark Gebo, a spiral read as \"G:\"), so its mace carries light, "
    "not a glyph.",
    "Effects, glows and sounds are phase 6b, apart from this work.",
]


def thumb(source, target, size):
    image = Image.open(source)
    image = image.convert("RGBA" if image.mode in ("RGBA", "LA", "P") else "RGB")
    image.thumbnail(size, Image.LANCZOS)
    if target.suffix == ".jpg":
        image.convert("RGB").save(target, quality=86)
    else:
        image.save(target)


def stand_in(name):
    """The stand-in a class picture replaced: the Knight's or the Archer's picture, which phase 1 had copied."""
    target = VIEWER / "classes" / f"was_{name}.png"
    shutil.copy2(ROOT / f"assets_dev/engine/hud_x2/menus/classes/{name}.png", target)
    return f"classes/{target.name}"


def main():
    for folder in ("book", "shots", "art", "classes"):
        (VIEWER / folder).mkdir(parents=True, exist_ok=True)
    subjects = {Path(entry["file"]).stem: entry["subject"]
                for entry in json.loads((PAGES / "art.json").read_text())}
    pages = {}
    for key, word in (("fury", "Fury"), ("runes", "Runes")):
        page = json.loads((PAGES / "mockup" / f"{key}.json").read_text())
        page["word"] = word
        for spell in page["spells"]:
            spell["subject"] = subjects[spell["stem"]]
        for name in [page["page"]] + [tab["file"] for tab in page["tabs"]] \
                + [spell[k] for spell in page["spells"] for k in "ab"]:
            shutil.copy2(PAGES / "mockup" / name, VIEWER / "book" / name)
        pages[key] = page

    captures = {}
    for size, label in RATIOS.items():
        shots = []
        for path in sorted((STUDY / "captures").glob(f"{size}_*.png")):
            key = path.stem.split("_", 1)[1]
            target = VIEWER / "shots" / f"{path.stem}.jpg"
            thumb(path, target, (1920, 1080))
            shots.append({"file": f"shots/{target.name}", "caption": CAPTION.get(key, key)})
        if shots:
            captures[label] = shots

    classes = []
    for info in CLASS_INFO:
        chosen = VIEWER / "classes" / f"{info['chosen']}.png"
        other = VIEWER / "classes" / f"{info['other']}.png"
        shutil.copy2(CLASSES / "runtime_x2" / f"{info['chosen']}.png", chosen)
        shutil.copy2(CLASSES / "runtime_x2" / f"{info['other']}.png", other)
        classes.append({"name": info["name"], "why": info["why"], "file": f"classes/{chosen.name}",
                        "other": f"classes/{other.name}", "was": stand_in(info["was"])})

    art = []
    for source, name, caption in [
            (PAGES / "masters/med_fury.png", "med_fury.jpg", "Fury medallion scene master (768 px)"),
            (PAGES / "masters/med_runes.png", "med_runes.jpg", "Runes medallion scene master (768 px)"),
            (PAGES / "masters/tab_fury_u.png", "tab_fury_u.png", "Fury tab emblem, selected"),
            (PAGES / "masters/tab_fury_d.png", "tab_fury_d.png", "Fury tab emblem, idle"),
            (PAGES / "masters/tab_runes_u.png", "tab_runes_u.png", "Runes tab emblem, selected (round 3)"),
            (PAGES / "masters/tab_runes_d.png", "tab_runes_d.png", "Runes tab emblem, idle (round 3)"),
            (PAGES / "raw/rejected/tab_runes_round1_u.png", "tab_runes_r1.png", "Rejected round 1: the X is Gebo"),
            (PAGES / "raw/rejected/tab_runes_round2_u.png", "tab_runes_r2.png", "Rejected round 2: read as \"G:\""),
            (PAGES / "previews/tabs_real_size.png", "tabs_real_size.png", "Left tabs at x2 and real size, beside "
             "Arcane's and Summoning's"),
            (PAGES / "previews/layout_check_fury.png", "layout_fury.jpg", "Fury layout: each picture's clearance"),
            (PAGES / "previews/layout_check_runes.png", "layout_runes.jpg", "Runes layout: each picture's clearance"),
            (CLASSES / "previews/sizes_in_game.png", "class_sizes.png", "Class picture variants and every installed "
             "picture at 64, 52 and 38 px")]:
        thumb(source, VIEWER / "art" / name, (1600, 1600))
        art.append({"file": f"art/{name}", "caption": caption})

    data = {"pages": pages, "captures": captures, "classes": classes, "texts": TEXTS, "art": art, "notes": NOTES}
    template = (STUDY / "scripts/viewer.template.html").read_text()
    html = template.replace("/*DATA*/null", json.dumps(data, separators=(",", ":")))
    (VIEWER / "index.html").write_text(html)
    count = sum(1 for path in VIEWER.rglob("*") if path.is_file())
    print(f"viewer/index.html, {count} files")


if __name__ == "__main__":
    main()
