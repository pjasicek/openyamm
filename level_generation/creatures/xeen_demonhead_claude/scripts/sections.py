#!/usr/bin/env python3
"""Sagittal sections (planes x = const) of work/raw_mesh.npz drawn with PIL: black piece 0 (face shell), red teeth,
blue the rest; 5 cm grid. Usage: sections.py out.png x0 x1 ..."""
import sys
import numpy as np
from PIL import Image, ImageDraw
d = np.load(sys.argv[0].rsplit('/', 2)[0] + '/work/raw_mesh.npz') if False else None
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = np.load(os.path.join(ROOT, 'work/raw_mesh.npz')); co, tri, lab = d['co'], d['tri'], d['label']
TEETH = set(int(k) for k in sys.argv[2].split(',')) if len(sys.argv) > 2 and ',' in sys.argv[2] else set()
xs = [float(x) for x in sys.argv[3:]] if TEETH else [float(x) for x in sys.argv[2:]]
S, W, H = 900, 600, 760
img = Image.new('RGB', (W * len(xs), H), 'white'); dr = ImageDraw.Draw(img)
def P(i, y, z): return (i * W + (y + 0.33) * S, H - 10 - z * S)
for i, x0 in enumerate(xs):
    for g in np.arange(-0.3, 0.35, 0.05):
        dr.line([P(i, g, 0), P(i, g, 0.82)], fill=(225, 225, 225))
    for g in np.arange(0, 0.85, 0.05):
        dr.line([P(i, -0.33, g), P(i, 0.33, g)], fill=(225, 225, 225))
    dr.text((i * W + 5, 5), f'x={x0}  (front -y at left)', fill='black')
    s = co[tri][:, :, 0] - x0
    cross = (s.min(1) < 0) & (s.max(1) > 0)
    for t in np.where(cross)[0]:
        p = co[tri[t]]; ss = s[t]; pts = []
        for a in range(3):
            b = (a + 1) % 3
            if (ss[a] < 0) != (ss[b] < 0):
                u = ss[a] / (ss[a] - ss[b]); pts.append(p[a] + (p[b] - p[a]) * u)
        if len(pts) == 2:
            k = int(lab[tri[t][0]])
            c = (0, 0, 0) if k == 0 else ((220, 0, 0) if k in TEETH else (60, 90, 220))
            dr.line([P(i, pts[0][1], pts[0][2]), P(i, pts[1][1], pts[1][2])], fill=c, width=2)
img.save(sys.argv[1])
