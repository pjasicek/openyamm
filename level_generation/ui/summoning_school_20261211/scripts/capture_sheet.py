"""Contact sheets of the review captures (captures/review/*.png), 4 x 6 per sheet, for reading them quickly.

python3 -I capture_sheet.py [capture folder]
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

STUDY = Path(__file__).resolve().parents[1]
WIDTH, HEIGHT, COLUMNS, ROWS = 400, 225, 4, 6


def main():
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else STUDY / "captures" / "review"
    files = sorted(path for path in folder.glob("*.png") if not path.name.startswith("sheet"))
    per_sheet = COLUMNS * ROWS
    for sheet_index in range(0, len(files), per_sheet):
        chunk = files[sheet_index:sheet_index + per_sheet]
        rows = (len(chunk) + COLUMNS - 1) // COLUMNS
        sheet = Image.new("RGB", (COLUMNS * WIDTH, rows * (HEIGHT + 16)), (20, 20, 20))
        draw = ImageDraw.Draw(sheet)
        for index, path in enumerate(chunk):
            image = Image.open(path).convert("RGB").resize((WIDTH, HEIGHT), Image.LANCZOS)
            x, y = (index % COLUMNS) * WIDTH, (index // COLUMNS) * (HEIGHT + 16)
            sheet.paste(image, (x, y))
            draw.text((x + 4, y + HEIGHT + 2), path.stem, fill=(235, 235, 235))
        out = folder / f"sheet_{sheet_index // per_sheet + 1}.jpg"
        sheet.save(out, quality=88)
        print(out)


if __name__ == "__main__":
    main()
