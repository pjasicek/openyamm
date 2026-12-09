"""A labelled sheet of native terrain tiles (assets_source/worlds/<world>/terrain_x2), to read road variants.

python3 -I tile_sheet.py <world> <out.png> <name> [<name> ...]
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[4]
CELL = 160


def main():
    world, out, names = sys.argv[1], Path(sys.argv[2]), sys.argv[3:]
    columns = min(8, len(names))
    rows = (len(names) + columns - 1) // columns
    sheet = Image.new("RGB", (columns * CELL, rows * (CELL + 16)), (40, 40, 40))
    draw = ImageDraw.Draw(sheet)
    for index, name in enumerate(names):
        x, y = index % columns * CELL, index // columns * (CELL + 16)
        path = ROOT / "assets_source/worlds" / world / "terrain_x2" / f"{name.lower()}.png"
        if path.exists():
            sheet.paste(Image.open(path).convert("RGB").resize((CELL - 4, CELL - 4)), (x + 2, y + 2))
        draw.text((x + 4, y + CELL), name if path.exists() else f"{name} missing", fill=(255, 255, 255))
    sheet.save(out)


if __name__ == "__main__":
    main()
