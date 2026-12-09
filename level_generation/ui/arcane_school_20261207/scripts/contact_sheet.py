"""Contact sheet of the study's masters on parchment (vignettes, medallion, tabs) and on black (masks, HUD), for review.

python3 -I contact_sheet.py [output.png]
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

STUDY = Path(__file__).resolve().parents[1]
MASTERS = STUDY / "masters"
CELL = 300


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else STUDY / "previews" / "contact_sheet.png"
    out.parent.mkdir(exist_ok=True)
    files = sorted(MASTERS.glob("*.png"))
    columns = 5
    rows = (len(files) + columns - 1) // columns
    sheet = Image.new("RGB", (columns * CELL, rows * (CELL + 20)), (40, 36, 32))
    draw = ImageDraw.Draw(sheet)
    for index, path in enumerate(files):
        image = Image.open(path)
        dark = path.name.startswith(("fx_", "hud_"))
        background = (0, 0, 0) if dark else (226, 206, 160)
        cell = Image.new("RGB", (CELL, CELL), background)
        if image.mode == "L":
            image = image.convert("RGB")
        image = image.convert("RGBA")
        image.thumbnail((CELL - 10, CELL - 10), Image.LANCZOS)
        cell.paste(image, ((CELL - image.width) // 2, (CELL - image.height) // 2), image)
        x, y = (index % columns) * CELL, (index // columns) * (CELL + 20)
        sheet.paste(cell, (x, y))
        draw.text((x + 4, y + CELL + 3), path.name, fill=(230, 230, 230))
    sheet.save(out)
    print(out)


if __name__ == "__main__":
    main()
