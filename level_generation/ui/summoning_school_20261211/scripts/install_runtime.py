"""Installs the Summoning page into the game:

- runtime_x2/sbsm000.png and sbsm01a/b..sbsm11a/b.png into assets_dev/engine/icons_x2 (0644, a temp file and a rename
  each, so a hard-linked older file is replaced rather than written through; Arcane's sbar* went only there too);
- the SpellbookPageSummoningSpell* rects in assets_dev/engine/ui/gameplay/spellbook.yml from mockup/page.json
  (centre offsets from the book's centre, size half the x2 picture), as Arcane's were set. Only those four keys of
  those eleven elements change; the file is replaced by rename.

python3 -I install_runtime.py
"""
import json
import os
import re
import shutil
from pathlib import Path

from PIL import Image

STUDY = Path(__file__).resolve().parents[1]
ROOT = STUDY.parents[2]
ICONS = ROOT / "assets_dev/engine/icons_x2"
LAYOUT = ROOT / "assets_dev/engine/ui/gameplay/spellbook.yml"
ELEMENTS = ["Summonbeast", "Wardally", "Mendally", "Summonfiend", "Empowerally", "Swap", "Spiritlink", "Bulwark",
            "Sacrificeally", "Conjureswarm", "Greatersummoning"]


def replace_file(target, write):
    temp = target.with_name(f".{target.name}.tmp")
    write(temp)
    os.chmod(temp, 0o644)
    os.replace(temp, target)


def install_icons():
    names = ["sbsm000"] + [f"sbsm{number:02d}{state}" for number in range(1, 12) for state in "ab"]
    for name in names:
        source = STUDY / "runtime_x2" / f"{name}.png"
        replace_file(ICONS / f"{name}.png", lambda temp, source=source: shutil.copyfile(source, temp))
    print(f"installed {len(names)} icons into {ICONS}")


def install_rects():
    page = json.loads((STUDY / "mockup/page.json").read_text())
    lines = LAYOUT.read_text().splitlines(keepends=True)
    for spell, suffix in zip(page["spells"], ELEMENTS):
        size = Image.open(STUDY / "runtime_x2" / f"sbsm{spell['id']:02d}b.png").size
        values = {"offset_x": round(spell["x"] - 320), "offset_y": round(spell["y"] - 240),
                  "width": size[0] // 2, "height": size[1] // 2}
        start = next(i for i, line in enumerate(lines)
                     if line.strip() == f"- id: SpellbookPageSummoningSpell{suffix}")
        index = start + 1
        while index < len(lines) and not lines[index].lstrip().startswith("- id:"):
            match = re.match(r"(\s*)(offset_x|offset_y|width|height): -?\d+\s*$", lines[index])
            if match:
                lines[index] = f"{match.group(1)}{match.group(2)}: {values[match.group(2)]}\n"
            index += 1
        print(f"SpellbookPageSummoningSpell{suffix}: {values}")
    replace_file(LAYOUT, lambda temp: temp.write_text("".join(lines)))


install_icons()
install_rects()
