"""A contact sheet: per design, the icon (enlarged), lane T's master, then three review views (batch_render.py output).
Usage: python3 -I scripts/contact_sheet.py <renders dir>[:<renders dir>...] <out.png> <design> [...]
(several folders: each view is taken from the first folder that has it, e.g. review/final_raw:review/relief)"""
import json
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DESIGNS = json.load(open(os.path.join(HERE, 'designs.json')))
CELL = 200


def main():
    renders, out, names = sys.argv[1], sys.argv[2], sys.argv[3:]
    sheet = Image.new('RGB', (CELL * 5, (CELL + 18) * len(names)), (48, 48, 52))
    draw = ImageDraw.Draw(sheet)
    for r, d in enumerate(names):
        y = r * (CELL + 18)
        entry = DESIGNS[d]
        draw.text((4, y + 3), f"{d}  {entry['title']}  length {entry['length']}", fill=(235, 235, 235))
        icon = Image.open(entry['icon_path']).convert('RGBA')
        scale = max(1, int(CELL * 0.9 / max(icon.size)))
        images = [icon.resize((icon.width * scale, icon.height * scale), Image.NEAREST),
                  Image.open(entry['painting']).convert('RGBA')]
        for view in ('above', 'three_quarter', 'low'):
            paths = [os.path.join(folder, f'{d}_{view}.png') for folder in renders.split(':')]
            path = next((p for p in paths if os.path.exists(p)), paths[0])
            images.append(Image.open(path).convert('RGBA') if os.path.exists(path) else None)
        for c, im in enumerate(images):
            if im is None:
                continue
            im = im.copy()
            im.thumbnail((CELL, CELL))
            sheet.paste(im, (c * CELL + (CELL - im.width) // 2, y + 18 + (CELL - im.height) // 2), im)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    sheet.save(out)
    print(out)


main()
