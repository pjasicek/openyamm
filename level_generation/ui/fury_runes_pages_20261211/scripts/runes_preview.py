"""Writes previews/runes_thunder_bolt_page.png: the Runes page as build_page.py composed it (Thunder Rune, Thunder Bolt,
Thunderclap), normal above and lit below, at half size.

python3 -I runes_preview.py (after build_page.py)
"""
from pathlib import Path

from PIL import Image, ImageDraw

STUDY = Path(__file__).resolve().parents[1]
PREVIEWS = STUDY / "previews"


def main():
    label_h = 28
    states = (("normal", "runes_page_normal.png"), ("lit", "runes_page_highlighted.png"))
    pages = [Image.open(PREVIEWS / name).convert("RGB") for _, name in states]
    half = (pages[0].width // 2, pages[0].height // 2)
    sheet = Image.new("RGB", (half[0] * 2 + 30, half[1] + label_h + 20), (40, 36, 32))
    draw = ImageDraw.Draw(sheet)
    for column, ((label, _), page) in enumerate(zip(states, pages)):
        x = 10 + column * (half[0] + 10)
        draw.text((x + 4, 16), f"Runes: Thunder Rune, Thunder Bolt, Thunderclap ({label})", fill=(235, 225, 205))
        sheet.paste(page.resize(half, Image.LANCZOS), (x, 10 + label_h))
    sheet.save(PREVIEWS / "runes_thunder_bolt_page.png")
    print(PREVIEWS / "runes_thunder_bolt_page.png")


if __name__ == "__main__":
    main()
