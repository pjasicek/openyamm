"""Crop several images at the same box side by side on grey (full size or scaled).

Usage: python3 crop.py <out.png> <x0> <y0> <x1> <y1> <scale> <img1> [<img2> ...]
"""
import sys

from PIL import Image


def main():
    out = sys.argv[1]
    x0, y0, x1, y1 = (int(v) for v in sys.argv[2:6])
    scale = float(sys.argv[6])
    paths = sys.argv[7:]
    tiles = []
    for p in paths:
        im = Image.open(p).convert('RGBA')
        bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
        c = Image.alpha_composite(bg, im).crop((x0, y0, x1, y1)).convert('RGB')
        if scale != 1.0:
            c = c.resize((int(c.width * scale), int(c.height * scale)), Image.LANCZOS)
        tiles.append(c)
    w = sum(t.width for t in tiles) + 8 * (len(tiles) - 1)
    h = max(t.height for t in tiles)
    sheet = Image.new('RGB', (w, h), (40, 40, 40))
    x = 0
    for t in tiles:
        sheet.paste(t, (x, 0))
        x += t.width + 8
    sheet.save(out)


if __name__ == '__main__':
    main()
