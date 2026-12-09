"""One review sheet: each guild's front and front-left renders side by side, a row per guild.

python3 -I overview_sheet.py   (writes review/guilds_overview.png)
"""
from pathlib import Path

from PIL import Image, ImageDraw

PROJECT = Path(__file__).resolve().parents[1]
LABELS = ["mm6", "mm7_harmondale", "mm7_bracada", "mm8"]
VIEWS = ["front", "front_left", "back_right"]


def main():
    cell_w, cell_h = 640, 400
    sheet = Image.new("RGB", (cell_w * len(VIEWS), (cell_h + 24) * len(LABELS)), (30, 30, 30))
    draw = ImageDraw.Draw(sheet)
    for row, label in enumerate(LABELS):
        y = row * (cell_h + 24)
        draw.text((6, y + 5), label, fill=(255, 255, 255))
        for column, view in enumerate(VIEWS):
            picture = Image.open(PROJECT / "review/models" / label / "textured" / f"{view}.png").convert("RGB")
            sheet.paste(picture.resize((cell_w, cell_h), Image.LANCZOS), (column * cell_w, y + 24))
    sheet.save(PROJECT / "review" / "guilds_overview.png")


if __name__ == "__main__":
    main()
