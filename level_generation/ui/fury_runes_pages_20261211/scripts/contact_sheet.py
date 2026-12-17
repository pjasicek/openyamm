"""Contact sheet of the study's masters on parchment (or the raw generations with --raw), for review.

python3 -I contact_sheet.py [--raw] [output.png]
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

STUDY = Path(__file__).resolve().parents[1]
CELL = 400


def main():
    raw = "--raw" in sys.argv
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    folder = STUDY / ("raw" if raw else "masters")
    out = Path(args[0]) if args else STUDY / "previews" / ("contact_sheet_raw.png" if raw else "contact_sheet.png")
    out.parent.mkdir(exist_ok=True)
    files = sorted(folder.glob("*.png"))
    columns = 4
    rows = (len(files) + columns - 1) // columns
    sheet = Image.new("RGB", (columns * CELL, rows * (CELL + 20)), (40, 36, 32))
    draw = ImageDraw.Draw(sheet)
    for index, path in enumerate(files):
        image = Image.open(path).convert("RGBA")
        cell = Image.new("RGB", (CELL, CELL), (226, 206, 160))
        image.thumbnail((CELL - 10, CELL - 10), Image.LANCZOS)
        cell.paste(image, ((CELL - image.width) // 2, (CELL - image.height) // 2), image)
        x, y = (index % columns) * CELL, (index // columns) * (CELL + 20)
        sheet.paste(cell, (x, y))
        draw.text((x + 4, y + CELL + 3), path.name, fill=(230, 230, 230))
    sheet.save(out)
    print(out)


if __name__ == "__main__":
    main()
