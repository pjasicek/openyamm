#!/usr/bin/env python3
"""Hidden-line-free wireframe views (all edges, front and side, orthographic) of npz meshes:
wire.py <out.png> <npz>... (npz = work/<part>.npz or a candidate)"""
import sys
import numpy as np
from PIL import Image, ImageDraw
out, files = sys.argv[1], sys.argv[2:]
tiles = []
for f in files:
    d = np.load(f); V, F = d['verts'], d['faces']
    row = []
    for yaw in (0, 90):
        a = np.radians(yaw)
        R = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
        p = V @ R.T
        lo, hi = p[:, :2].min(0), p[:, :2].max(0); s = 560 / (hi - lo).max()
        im = Image.new('RGB', (600, 600), (20, 20, 24)); dr = ImageDraw.Draw(im)
        q = (p[:, :2] - lo) * s + 20
        for t in F:
            pts = [(q[i, 0], 600 - q[i, 1]) for i in t]
            dr.line(pts + [pts[0]], fill=(200, 200, 160), width=1)
        dr.text((5, 5), f'{f.split("/")[-1]} {len(F)}', fill=(255, 255, 0))
        row.append(im)
    tiles.append(row)
sheet = Image.new('RGB', (1200, 600 * len(tiles)))
for r, row in enumerate(tiles):
    for c, im in enumerate(row):
        sheet.paste(im, (c * 600, r * 600))
sheet.save(out)
