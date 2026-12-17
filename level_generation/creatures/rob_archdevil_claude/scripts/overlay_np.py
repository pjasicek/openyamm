#!/usr/bin/env python3
"""Front and side point overlays of two body dumps (dump_body.py): B (reference) red, A coloured by part.
Prints per-region nearest distances of A's part-1 vertices to B's. Args: <a npz> <b npz> <out png> [title]"""
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import cKDTree
a, b = np.load(sys.argv[1]), np.load(sys.argv[2]); out = sys.argv[3]
A, B = a['P'], b['P']
PAL = [(120, 120, 120), (40, 90, 230), (230, 200, 40), (40, 180, 60), (160, 60, 200), (20, 200, 200), (250, 130, 20),
       (150, 90, 40), (230, 60, 160), (90, 160, 250), (0, 120, 90), (180, 180, 0), (255, 255, 255)]
S = 420; W = 2.6
im = Image.new('RGB', (2 * int(W * S) // 2 + 20, int(2.4 * S)), (250, 250, 250)); d = ImageDraw.Draw(im)
for k, (i, j) in enumerate(((0, 2), (1, 2))):
    ox = k * int(W * S) // 2 + int(0.65 * S) + 10
    for Q, col in ((B, None), (A, 'part')):
        for idx, p in enumerate(Q):
            x = ox + p[i] * S; y = (0.95 - p[j]) * S
            c = (230, 40, 40) if col is None else PAL[int(a['vp'][idx]) % len(PAL)]
            d.point((x, y), fill=c)
im.save(out)
t = cKDTree(B[b['vp'] == 1] if (b['vp'] == 1).any() else B)
sk = a['vp'] == 1
dd, _ = t.query(A[sk]); Q = A[sk]
for nm, m in (('feet', Q[:, 2] < -1.26), ('hands', (np.abs(Q[:, 0]) > 0.45) & (Q[:, 2] < 0)),
              ('face', (Q[:, 2] > 0.58) & (Q[:, 1] < -0.04) & (np.abs(Q[:, 0]) < 0.08)),
              ('upperarm', (np.abs(Q[:, 0]) > 0.22) & (Q[:, 2] > 0.05) & (Q[:, 2] < 0.3))):
    if m.any(): print(f'{nm}: n {m.sum()} median {np.median(dd[m])*1000:.0f} mm p90 {np.quantile(dd[m], 0.9)*1000:.0f} mm')
