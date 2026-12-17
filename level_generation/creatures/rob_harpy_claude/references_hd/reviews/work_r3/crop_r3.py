"""Crop the same box from several images onto grey, side by side.

usage: python3 crop_r3.py <out.png> <x0,y0,x1,y1> <scale> <img1> [img2 ...]
"""
import sys

from PIL import Image


def main():
    out = sys.argv[1]
    box = tuple(int(v) for v in sys.argv[2].split(','))
    scale = float(sys.argv[3])
    tiles = []
    for p in sys.argv[4:]:
        im = Image.open(p).convert('RGBA')
        bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
        c = Image.alpha_composite(bg, im).crop(box)
        if scale != 1:
            c = c.resize((int(c.width * scale), int(c.height * scale)), Image.LANCZOS)
        tiles.append(c.convert('RGB'))
    w = sum(t.width for t in tiles) + 8 * (len(tiles) - 1)
    h = max(t.height for t in tiles)
    sheet = Image.new('RGB', (w, h), (40, 40, 40))
    x = 0
    for t in tiles:
        sheet.paste(t, (x, 0))
        x += t.width + 8
    sheet.save(out)


main()
