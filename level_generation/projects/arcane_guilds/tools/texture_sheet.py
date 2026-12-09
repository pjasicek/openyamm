"""A labelled sheet of world face textures (the x4 masters from assets_source), for style reference.

python3 -I texture_sheet.py <world> <out.png> <name> [<name> ...]
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[4]
CELL = 256


def main():
    world, out, names = sys.argv[1], Path(sys.argv[2]), sys.argv[3:]
    columns = min(6, len(names))
    rows = (len(names) + columns - 1) // columns
    sheet = Image.new("RGB", (columns * CELL, rows * (CELL + 18)), (40, 40, 40))
    draw = ImageDraw.Draw(sheet)
    for index, name in enumerate(names):
        path = ROOT / "assets_source/worlds" / world / "textures_x4" / f"{name.lower()}.png"
        x, y = index % columns * CELL, index // columns * (CELL + 18)
        if path.exists():
            image = Image.open(path).convert("RGB")
            bitmap = path.parents[1] / "textures" / f"{name.lower()}.bmp"
            native = Image.open(bitmap).size if bitmap.exists() else (image.width // 4, image.height // 4)
            image.thumbnail((CELL - 4, CELL - 4))
            sheet.paste(image, (x + 2, y + 2))
            label = f"{name} {native[0]}x{native[1]}"
        else:
            label = f"{name} missing"
        draw.text((x + 4, y + CELL + 2), label, fill=(255, 255, 255))
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)


if __name__ == "__main__":
    main()
