#!/usr/bin/env python3
"""T -> R phase, lane B1: draw the LOD0 pieces of a family's dump above a height in front, side and back views, each
listed piece in its own colour with its number at its centroid, the rest grey (to choose head_split.json parts).
Usage: t2r_piece_plot.py <family> <out png> <ymin> <piece> [<piece> ...]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import sparse
from scipy.sparse.csgraph import connected_components

CREATURES = Path(__file__).resolve().parents[2]
family, out, ymin = sys.argv[1], sys.argv[2], float(sys.argv[3])
chosen = [int(x) for x in sys.argv[4:]]
d = np.load(CREATURES / f'rob_{family}_claude' / 'work' / 'lod0_before.npz', allow_pickle=True)
tri, pos = d['tri'], d['pos']
weld = d['weld'] if 'weld' in d.files else np.arange(len(pos))
wt = weld[tri]
n = int(weld.max()) + 1
rows = np.concatenate([wt[:, 0], wt[:, 1], wt[:, 2]])
cols = np.concatenate([wt[:, 1], wt[:, 2], wt[:, 0]])
_, lab = connected_components(sparse.coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, n)), directed=False)
tl = lab[wt[:, 0]]
cen = pos[tri].mean(1)
sel = cen[:, 1] > ymin
P = pos[tri[sel]]
lo, hi = P.reshape(-1, 3).min(0), P.reshape(-1, 3).max(0)
S = 700
span = float(max(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2])) * 1.05
palette = [(230, 120, 30), (40, 170, 80), (200, 60, 160), (50, 140, 230), (220, 200, 40), (140, 90, 220),
           (30, 200, 200), (230, 70, 70), (120, 200, 40), (250, 150, 190)]
# (name, screen-right axis, its sign, depth axis toward the camera, its sign)
views = [('front (camera +z)', 0, 1, 2, 1), ('left (camera +x)', 2, -1, 0, 1), ('back (camera -z)', 0, -1, 2, -1),
         ('right (camera -x)', 2, 1, 0, -1)]
img = Image.new('RGB', (S * 4, S + 30), (40, 40, 40))
dr = ImageDraw.Draw(img)
c = (lo + hi) / 2
for k, (name, ax, us, az, sign) in enumerate(views):
    ox = k * S
    dr.text((ox + 8, 8), f'{family} {name} y>{ymin}', fill=(255, 255, 255))

    def proj(p):
        u = (p[..., ax] - c[ax]) * us
        return np.stack([ox + S / 2 + u / span * S, 30 + S / 2 - (p[..., 1] - c[1]) / span * S], -1)

    order = np.argsort(sign * cen[sel][:, az])            # far to near
    idx = np.nonzero(sel)[0][order]
    for t in idx:
        pc = proj(pos[tri[t]])
        col = palette[chosen.index(tl[t]) % len(palette)] if tl[t] in chosen else (120, 120, 120)
        dr.polygon([tuple(x) for x in pc], fill=col, outline=(20, 20, 20))
    for j, p in enumerate(chosen):
        m = (tl == p) & sel
        if m.any():
            q = proj(cen[m].mean(0))
            dr.text((q[0], q[1]), str(p), fill=(255, 255, 255))
img.save(out)
print('wrote', out)
