#!/usr/bin/env python3
"""Two-column contact sheet of a tour's captures (<name>.png left, <name>_live.png right), HUD rows cropped.

python3 tour_sheet.py <capture dir> <out.jpg> [width per image]"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw


def main():
    src, out = Path(sys.argv[1]), sys.argv[2]
    w = int(sys.argv[3]) if len(sys.argv) > 3 else 800
    names = sorted(p.stem for p in src.glob('*.png') if not p.stem.endswith('_live'))
    rows = []
    for n in names:
        pair = []
        for stem in (n, n + '_live'):
            p = src / f'{stem}.png'
            if p.exists():
                im = Image.open(p).convert('RGB')
                im = im.crop((0, int(im.height * 0.08), im.width, int(im.height * 0.74)))
                pair.append(im.resize((w, int(im.height * w / im.width))))
        rows.append((n, pair))
    h = sum(max(i.height for i in pair) for _, pair in rows)
    sheet = Image.new('RGB', (2 * w, h), (20, 20, 20))
    d = ImageDraw.Draw(sheet)
    y = 0
    for n, pair in rows:
        for k, im in enumerate(pair):
            sheet.paste(im, (k * w, y))
        d.text((6, y + 4), n, fill=(255, 255, 0))
        y += max(i.height for i in pair)
    sheet.save(out, quality=85)
    print('WROTE', out, sheet.size)


if __name__ == '__main__':
    main()
