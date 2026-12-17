"""Cross-sections of tier C's neck: triangle edges cut by planes x = const (sagittal, y-z) and z = const (horizontal,
x-y), body part 1 tan, helm/inner head 21 pink, pauldrons 22 cyan, others grey. Args: <npz> <out png> [extra npz with
co/tri drawn yellow (a gorget)]"""
import sys
import numpy as np
from PIL import Image, ImageDraw

d = np.load(sys.argv[1]); co, tri, lab = d['co'], d['tri'], d['lab']
fl = lab[tri[:, 0]]
sel = np.isin(fl, [1, 5, 20, 21, 22, 23])
tri, fl = tri[sel], fl[sel]
extra = np.load(sys.argv[3]) if len(sys.argv) > 3 else None
COL = {1: (225, 175, 135), 21: (235, 110, 210), 22: (110, 210, 215)}


def cut(co, tri, axis, val):
    P = co[tri]; s = P[:, :, axis] - val
    segs = []
    for f in range(len(tri)):
        pts = []
        for a, b in ((0, 1), (1, 2), (2, 0)):
            if (s[f, a] > 0) != (s[f, b] > 0):
                t = s[f, a] / (s[f, a] - s[f, b]); pts.append(P[f, a] + t * (P[f, b] - P[f, a]))
        if len(pts) == 2: segs.append((f, pts[0], pts[1]))
    return segs


def panel(axis, val, u, v, rng, title, S=600):
    im = Image.new('RGB', (S, S), (45, 45, 45)); dr = ImageDraw.Draw(im)
    (u0, u1), (v0, v1) = rng
    X = lambda p: ((p[u] - u0) / (u1 - u0) * S, S - (p[v] - v0) / (v1 - v0) * S)
    for f, a, b in cut(co, tri, axis, val):
        dr.line([*X(a), *X(b)], fill=COL.get(int(fl[f]), (160, 160, 160)), width=2)
    if extra is not None:
        for f, a, b in cut(extra['co'], extra['tri'], axis, val):
            dr.line([*X(a), *X(b)], fill=(255, 240, 0), width=2)
    for k in range(int(np.ceil(v0 * 50)), int(v1 * 50) + 1):
        y = S - (k / 50 - v0) / (v1 - v0) * S; dr.line([0, y, 8, y], fill=(255, 255, 255)); dr.text((10, y - 6), f'{k / 50:.2f}', fill=(200, 200, 200))
    dr.text((S // 2, 4), title, fill=(255, 255, 255))
    return im


tiles = [panel(0, 0.0, 1, 2, ((-0.15, 0.25), (0.6, 1.0)), 'x=0  (u = y: front left, back right)'),
         panel(0, 0.04, 1, 2, ((-0.15, 0.25), (0.6, 1.0)), 'x=0.04'),
         panel(1, 0.09, 0, 2, ((-0.2, 0.2), (0.6, 1.0)), 'y=0.09 (coronal)')]
for z in (0.72, 0.76, 0.79, 0.81, 0.83):
    tiles.append(panel(2, z, 0, 1, ((-0.2, 0.2), (-0.12, 0.28)), f'z={z} (x right, y up = back)'))
out = Image.new('RGB', (2400, 1200))
for i, im in enumerate(tiles):
    out.paste(im, ((i % 4) * 600, (i // 4) * 600))
out.save(sys.argv[2]); print('SLICE', sys.argv[2])
