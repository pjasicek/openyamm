#!/usr/bin/env python3
"""A labelled contact sheet of NPC portraits of one world (icons_x2/npcNNNN.png) in an id range, with how many NPC
rows already use each picture, for choosing teacher portraits.

python3 -I portrait_sheet.py <world> <first> <last> <out.png>
"""
import collections
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[4]


def main():
    world, first, last, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), Path(sys.argv[4])
    uses = collections.Counter()
    for line in (ROOT / "assets_dev/engine/data_tables/npc.txt").read_text(encoding="latin-1").splitlines():
        cells = line.split("\t")
        if len(cells) > 2 and cells[0].isdigit():
            uses[cells[2].strip()] += 1
    folder = ROOT / "assets_dev/worlds" / world / "icons_x2"
    found = [(i, folder / f"npc{i:04d}.png") for i in range(first, last + 1) if (folder / f"npc{i:04d}.png").exists()]
    cell, columns = 128, 10
    rows = (len(found) + columns - 1) // columns
    sheet = Image.new("RGB", (columns * cell, rows * (cell + 16)), (30, 30, 30))
    draw = ImageDraw.Draw(sheet)
    for index, (number, path) in enumerate(found):
        x, y = index % columns * cell, index // columns * (cell + 16)
        image = Image.open(path).convert("RGB")
        image.thumbnail((cell, cell))
        sheet.paste(image, (x, y))
        draw.text((x + 2, y + cell + 2), f"{number:04d} x{uses[f'{number:04d}']}", fill=(240, 240, 240))
    sheet.save(out)
    print(out, len(found))


if __name__ == "__main__":
    main()
