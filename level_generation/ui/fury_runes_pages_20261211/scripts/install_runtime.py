"""Installs the Fury and Runes pages and tabs into the game (replacing phase 3's placeholders, copies of Summoning's
and Arcane's art):

- runtime_x2/sbfu000, sbfu01a/b..sbfu03a/b, sbru000, sbru01a/b..sbru03a/b and the left tabs stfud_l, stfuu_l, strud_l,
  struu_l into assets_dev/engine/icons_x2 (0644, a temp file and a rename each, so a hard-linked older file is
  replaced rather than written through);
- the SpellbookPageFurySpell* and SpellbookPageRunesSpell* rects in assets_dev/engine/ui/gameplay/spellbook.yml from
  mockup/<page>.json (centre offsets from the book's centre, size half the x2 picture). Only those four keys of those
  six elements change; the file is replaced by rename.

Pages named on the command line are installed alone (their page picture and three pictures, their rects); with no
name every page and the tabs. Thunder Bolt replaced Fire Rune on 2026-12-11 and only the Runes page was installed
again: sbru01 Thunder Rune, sbru02 Thunder Bolt, sbru03 Thunderclap, the rects SpellbookPageRunesSpellThunderrune,
...Thunderbolt, ...Thunderclap (the Fury page's rects, Terrify's and Whirlwind's included, stay as they are).

python3 -I install_runtime.py            every page and the tabs
python3 -I install_runtime.py runes      the Runes page only
"""
import json
import os
import re
import shutil
import sys
from pathlib import Path

from PIL import Image

STUDY = Path(__file__).resolve().parents[1]
ROOT = STUDY.parents[2]
ICONS = ROOT / "assets_dev/engine/icons_x2"
LAYOUT = ROOT / "assets_dev/engine/ui/gameplay/spellbook.yml"
PAGES = {"fury": ("sbfu", "Fury", ["Cleave", "Secondwind", "Frenzy"]),
         "runes": ("sbru", "Runes", ["Thunderrune", "Thunderbolt", "Thunderclap"])}
TABS = ["stfud_l", "stfuu_l", "strud_l", "struu_l"]


def replace_file(target, write):
    temp = target.with_name(f".{target.name}.tmp")
    write(temp)
    os.chmod(temp, 0o644)
    os.replace(temp, target)


def install_icons(chosen):
    names = list(TABS) if len(chosen) == len(PAGES) else []
    for prefix, _, _ in (PAGES[page] for page in chosen):
        names += [f"{prefix}000"] + [f"{prefix}{number:02d}{state}" for number in range(1, 4) for state in "ab"]
    installed = []
    for name in names:
        source = STUDY / "runtime_x2" / f"{name}.png"
        target = ICONS / f"{name}.png"
        if target.exists() and target.read_bytes() == source.read_bytes():
            continue
        replace_file(target, lambda temp, source=source: shutil.copyfile(source, temp))
        installed.append(name)
    print(f"installed {len(installed)} icons into {ICONS} ({len(names) - len(installed)} already current): "
          f"{', '.join(installed)}")


def install_rects(chosen):
    lines = LAYOUT.read_text().splitlines(keepends=True)
    for page_name in chosen:
        prefix, school, elements = PAGES[page_name]
        page = json.loads((STUDY / "mockup" / f"{page_name}.json").read_text())
        for spell, suffix in zip(page["spells"], elements):
            size = Image.open(STUDY / "runtime_x2" / f"{prefix}{spell['id']:02d}b.png").size
            values = {"offset_x": round(spell["x"] - 320), "offset_y": round(spell["y"] - 240),
                      "width": size[0] // 2, "height": size[1] // 2}
            element = f"SpellbookPage{school}Spell{suffix}"
            start = next(i for i, line in enumerate(lines) if line.strip() == f"- id: {element}")
            index = start + 1
            while index < len(lines) and not lines[index].lstrip().startswith("- id:"):
                match = re.match(r"(\s*)(offset_x|offset_y|width|height): -?\d+\s*$", lines[index])
                if match:
                    lines[index] = f"{match.group(1)}{match.group(2)}: {values[match.group(2)]}\n"
                index += 1
            print(f"{element}: {values}")
    replace_file(LAYOUT, lambda temp: temp.write_text("".join(lines)))


CHOSEN = sys.argv[1:] or list(PAGES)
install_icons(CHOSEN)
install_rects(CHOSEN)
