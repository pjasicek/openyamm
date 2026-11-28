#!/usr/bin/env python3
"""Lane V-P's render sheet: every finished prop's review strip (front, three-quarter, side, back, top), labelled,
beside its concept crop, in one image. Usage: sheet.py <out.jpg>"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

KIT = Path(__file__).resolve().parents[1]
REPO = KIT.parents[2]
CONCEPT = REPO / 'level_generation/projects/hesper_hive/concept'
ROWS = []   # V-P: built from props.json (concept crop | review strip), see rows()


def rows():
    import json
    props = json.loads((KIT / 'props.json').read_text())
    out = []
    for name, e in props.items():
        if not isinstance(e, dict):
            continue
        path, box = e['crop']
        strip = name + ('_actor_tex' if e.get('kind') == 'actor' and False else '_tex')
        out.append((f"{e['title']} ({name}, {e['height'] / 80:.1f} m)", strip, REPO / path, tuple(box) if box else None))
    return out


def main(out):
    cell = 260
    width = cell * 6
    canvas = Image.new('RGB', (width, cell * len(rows())), (38, 34, 38))
    draw = ImageDraw.Draw(canvas)
    try:
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 15)
    except OSError:
        font = ImageFont.load_default()
    for row, (label, strip, concept, box) in enumerate(rows()):
        y = row * cell
        if concept:
            image = Image.open(concept).convert('RGB')
            if box:
                image = image.crop(box)
            image.thumbnail((cell - 8, cell - 8))
            canvas.paste(image, (4 + (cell - 8 - image.width) // 2, y + 4 + (cell - 8 - image.height) // 2))
        path = KIT / 'review' / (strip + '.png')
        if path.exists():
            image = Image.open(path).convert('RGB').resize((cell * 5, cell))
            canvas.paste(image, (cell, y))
        draw.text((cell + 8, y + 6), label, fill=(240, 232, 220), font=font)
    canvas.save(out, quality=88)
    print('SHEET', out)


if __name__ == '__main__':
    main(sys.argv[1])
