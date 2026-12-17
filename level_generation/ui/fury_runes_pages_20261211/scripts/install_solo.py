"""Installs the Fury page's solo pictures (Terrify, Whirlwind; scripts/build_solo.py) into the game:

- runtime_x2/sbfu04a/b (Terrify) and sbfu05a/b (Whirlwind) into assets_dev/engine/icons_x2 (0644, lowercase, a temp
  file and a rename each, so a hard-linked older file is replaced rather than written through);
- two elements in assets_dev/engine/ui/gameplay/spellbook.yml, right after SpellbookPageFurySpellFrenzy:
  SpellbookPageFurySpellTerrify, a copy of SpellbookPageFurySpellCleave's element (same anchor, offset, size,
  z_index, interactive) with the assets sbfu04b / sbfu04a / sbfu04a, and SpellbookPageFurySpellWhirlwind, a copy of
  SpellbookPageFurySpellFrenzy's with sbfu05b / sbfu05a / sbfu05a. A rerun replaces the two elements with fresh
  copies (so they follow Cleave's and Frenzy's rects); the file is replaced by rename.

Which spell the page shows in a slot (Cleave or Terrify, Frenzy or Whirlwind) is the game's choice (MAW solo run),
not this script's.

python3 -I install_solo.py            install
python3 -I install_solo.py --check    report only (writes nothing)
"""
import os
import shutil
import sys
from pathlib import Path

from PIL import Image

STUDY = Path(__file__).resolve().parents[1]
ROOT = STUDY.parents[2]
ICONS = ROOT / "assets_dev/engine/icons_x2"
LAYOUT = ROOT / "assets_dev/engine/ui/gameplay/spellbook.yml"
# (new element, element whose rect it copies, its picture number, the copied element's picture number)
SOLO = [("SpellbookPageFurySpellTerrify", "SpellbookPageFurySpellCleave", 4, 1),
        ("SpellbookPageFurySpellWhirlwind", "SpellbookPageFurySpellFrenzy", 5, 3)]
AFTER = "SpellbookPageFurySpellFrenzy"


def replace_file(target, write):
    temp = target.with_name(f".{target.name}.tmp")
    write(temp)
    os.chmod(temp, 0o644)
    os.replace(temp, target)


def block(lines, element):
    """The [start, end) lines of the element "- id: <element>": up to the next line indented no deeper than it."""
    start = next((i for i, line in enumerate(lines) if line.strip() == f"- id: {element}"), None)
    if start is None:
        return None
    indent = len(lines[start]) - len(lines[start].lstrip())
    end = start + 1
    while end < len(lines):
        line = lines[end]
        if line.strip() and len(line) - len(line.lstrip()) <= indent:
            break
        end += 1
    return start, end


def new_layout(lines):
    """The layout with the two solo elements (re)made from Cleave's and Frenzy's and placed after Frenzy's."""
    lines = list(lines)
    for element, _, _, _ in SOLO:
        span = block(lines, element)
        if span:
            del lines[span[0]:span[1]]
    made = []
    for element, source, number, source_number in SOLO:
        span = block(lines, source)
        if span is None:
            raise SystemExit(f"{source} not found in {LAYOUT}")
        old_stem, new_stem = f"sbfu{source_number:02d}", f"sbfu{number:02d}"
        copied = [line.replace(f"- id: {source}", f"- id: {element}") for line in lines[span[0]:span[1]]]
        copied = [line.replace(old_stem + "a", new_stem + "a").replace(old_stem + "b", new_stem + "b")
                  for line in copied]
        made += copied
    span = block(lines, AFTER)
    return lines[:span[1]] + made + lines[span[1]:], made


def check_sizes():
    ok = True
    for element, source, number, source_number in SOLO:
        reference = Image.open(STUDY / "runtime_x2" / f"sbfu{source_number:02d}b.png").size
        for state in "ab":
            size = Image.open(STUDY / "runtime_x2" / f"sbfu{number:02d}{state}.png").size
            if size != reference:
                print(f"ERROR sbfu{number:02d}{state} is {size}, sbfu{source_number:02d}b is {reference}")
                ok = False
    return ok


def main():
    check = "--check" in sys.argv
    if not check_sizes():
        raise SystemExit(1)
    names = [f"sbfu{number:02d}{state}" for _, _, number, _ in SOLO for state in "ab"]
    for name in names:
        source = STUDY / "runtime_x2" / f"{name}.png"
        target = ICONS / f"{name}.png"
        if check:
            state = "missing" if not target.exists() else \
                ("same" if target.read_bytes() == source.read_bytes() else "differs")
            print(f"{target.relative_to(ROOT)}: {state}")
        else:
            replace_file(target, lambda temp, source=source: shutil.copyfile(source, temp))
    if not check:
        print(f"installed {len(names)} icons into {ICONS}")

    lines = LAYOUT.read_text().splitlines(keepends=True)
    updated, made = new_layout(lines)
    if check:
        present = [element for element, _, _, _ in SOLO if block(lines, element)]
        print(f"{LAYOUT.relative_to(ROOT)}: " + ("up to date" if updated == lines else
              f"would change (present now: {present or 'none'}); the elements it writes after {AFTER}:"))
        if updated != lines:
            print("".join(made), end="")
        return
    if updated != lines:
        replace_file(LAYOUT, lambda temp: temp.write_text("".join(updated)))
    print(f"{LAYOUT.relative_to(ROOT)}: " + ("updated" if updated != lines else "already up to date"))


if __name__ == "__main__":
    main()
