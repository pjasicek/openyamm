#!/usr/bin/env python3
"""Contact sheet per Vharakesh concept-art batch (lane K2b, as map 1's).

    python3 contact_sheet.py <batch> [...]  ->  <batch>/contact_sheet.jpg
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
TILE_W = 768


def font(size):
    for path in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/TTF/DejaVuSans.ttf'):
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def sheet(batch):
    folder = HERE / batch
    shots = sorted(p for p in folder.glob('*.png') if not p.name.startswith(('layout_', 'contact')))
    if not shots:
        print('no images in', folder)
        return
    tiles = []
    for p in shots:
        im = Image.open(p).convert('RGB')
        im = im.resize((TILE_W, round(im.height * TILE_W / im.width)))
        tiles.append((p.stem, im))
    cols = 2 if len(tiles) > 1 else 1
    rows = (len(tiles) + cols - 1) // cols
    th = max(t.height for _, t in tiles)
    pad, cap = 8, 30
    out = Image.new('RGB', (cols * (TILE_W + pad) + pad, rows * (th + cap + pad) + pad), (12, 10, 12))
    d = ImageDraw.Draw(out)
    f = font(20)
    for i, (name, im) in enumerate(tiles):
        x = pad + (i % cols) * (TILE_W + pad)
        y = pad + (i // cols) * (th + cap + pad)
        d.text((x + 4, y + 4), name, fill=(235, 225, 210), font=f)
        out.paste(im, (x, y + cap))
    dst = folder / 'contact_sheet.jpg'
    out.save(dst, quality=88)
    print('wrote', dst)


if __name__ == '__main__':
    for b in sys.argv[1:]:
        sheet(b)
