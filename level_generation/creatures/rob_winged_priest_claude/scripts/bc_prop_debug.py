"""Overlay of the fitted crescent outline (prop.json) on each tier's 01 and 02 (mirrored) master crops, for reading.
Usage: python3 bc_prop_debug.py <prop dir> <prop.json> <out png>"""
import sys, os, json
import numpy as np
from PIL import Image, ImageDraw

src, pj, out = sys.argv[1:4]
P = json.load(open(pj))
poly = [tuple(p) for p in P['crescent']['outline_px']]
tiles = []
for d in (src, os.path.join(src, 'tier_c')):
    for name, mir in (('01_front.png', False), ('02_back.png', True)):
        im = Image.open(os.path.join(d, name)).convert('RGBA')
        if mir:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        bg = Image.new('RGBA', im.size, (90, 120, 90, 255)); bg.alpha_composite(im)
        dr = ImageDraw.Draw(bg)
        dr.line(poly + [poly[0]], fill=(255, 0, 0, 255), width=2)
        bx, by = P['block_centre_px']
        dr.rectangle([bx - 36, by - 40, bx + 36, by + 32], outline=(0, 255, 255, 255), width=2)
        tiles.append(bg.crop((250, 330, 780, 760)))
w, h = tiles[0].size
s = Image.new('RGB', (w * 4, h))
for i, t in enumerate(tiles):
    s.paste(t.convert('RGB'), (i * w, 0))
s.save(out)
