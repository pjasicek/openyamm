"""Builds the study's review page, viewer/: the Summoning spellbook page (live, hover to light a spell), the in-game
captures at 16:9 and 4:3, every spell's normal and lit picture, and the masters.

Inputs: mockup/ (build_page.py), captures/ (scripts/capture/), masters/, art.json. viewer/index.html is
scripts/viewer.template.html with the data inlined, so the page also opens from disk.

python3 -I build_viewer.py
"""
import json
import shutil
from pathlib import Path

from PIL import Image

STUDY = Path(__file__).resolve().parents[1]
ROOT = STUDY.parents[2]
VIEWER = STUDY / "viewer"
TAB_STUDY = ROOT / "level_generation/ui/spellbook_left_tabs_20261211"

CAPTION = {"1_summoner_page": "Vela (Grandmaster): the Summoning page",
           "2_hover_summon_beast": "Pointer on Summon Beast (lit)",
           "3_hover_greater_summoning": "Pointer on Greater Summoning (lit)",
           "4_novice_page": "Nim (Novice): the first three spells"}
RATIOS = {"1920x1080": "16:9 (1920 x 1080)", "1440x1080": "4:3 (1440 x 1080)"}

NOTES = [
    "Installed: page sbsm000 and pictures sbsm01a/b to sbsm11a/b in assets_dev/engine/icons_x2 (the Arcane art went "
    "only there too), and the SpellbookPageSummoningSpell* rects in assets_dev/engine/ui/gameplay/spellbook.yml "
    "from layout.json.",
    "The tab is the Summoning tab made earlier today (level_generation/ui/spellbook_left_tabs_20261211), unchanged.",
    "Study folder: level_generation/ui/summoning_school_20261211 (README.md has the rebuild order: Codex batches, "
    "layout_page.py, build_page.py, install_runtime.py, the captures, this viewer).",
    "Every picture was checked for real-world symbols (no pentagram, hexagram or real letters); the summoning circles "
    "are plain rings with ticks and invented glyphs.",
]


def thumb(source, target, size):
    image = Image.open(source)
    image = image.convert("RGBA" if image.mode in ("RGBA", "LA", "P") else "RGB")
    image.thumbnail(size, Image.LANCZOS)
    if target.suffix == ".jpg":
        image.convert("RGB").save(target, quality=86)
    else:
        image.save(target)


def main():
    for folder in ("book", "shots", "art"):
        (VIEWER / folder).mkdir(parents=True, exist_ok=True)
    page = json.loads((STUDY / "mockup/page.json").read_text())
    subjects = {Path(entry["file"]).stem: entry["subject"] for entry in json.loads((STUDY / "art.json").read_text())}
    for spell in page["spells"]:
        spell["subject"] = subjects[spell["stem"]]
    for name in [page["page"]] + [tab["file"] for tab in page["tabs"]] \
            + [spell[key] for spell in page["spells"] for key in "ab"]:
        shutil.copy2(STUDY / "mockup" / name, VIEWER / "book" / name)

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

    art = []
    for source, name, caption in [
            (STUDY / "masters/med_summoning.png", "med_summoning.png", "Medallion scene master (768 px)"),
            (TAB_STUDY / "masters/tab_summoning_u.png", "tab_summoning_u.png", "Summoning tab emblem (kept)"),
            (STUDY / "previews/summoning_page_highlighted.png", "page_lit.jpg", "The page with every picture lit"),
            (STUDY / "previews/layout_check.png", "layout_check.jpg",
             "Layout check: page ink in red, each picture's clearance")]:
        thumb(source, VIEWER / "art" / name, (1280, 1280))
        art.append({"file": f"art/{name}", "caption": caption})

    data = {"page": page, "captures": captures, "art": art, "notes": NOTES}
    template = (STUDY / "scripts/viewer.template.html").read_text()
    html = template.replace("/*DATA*/null", json.dumps(data, separators=(",", ":")))
    (VIEWER / "index.html").write_text(html)
    count = sum(1 for path in VIEWER.rglob("*") if path.is_file())
    print(f"viewer/index.html, {count} files")


if __name__ == "__main__":
    main()
