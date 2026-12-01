#!/usr/bin/env python3
"""Quick orthographic views of the LOD0 rest mesh coloured by set (no Blender): kept faces grey, groups coloured
(0 tan = ladder ratio, 1 green, 2 blue, 3 magenta, 4 orange, 5 cyan), Lambert shading, painter's order.
Usage: set_view.py <glb> <node> <glb_sets npz> <out.png> [zoom_centre_x,y,z zoom_size_m]"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).parent))
import common_sets as C  # noqa: E402
glb, node, sets, out = sys.argv[1:5]
doc, pr = C.load(glb, node); P = pr['POSITION'].astype(float); T = pr['T']
s = np.load(sets); keep, group = s['keep'], s['group']
COL = {0: (210, 170, 110), 1: (90, 190, 90), 2: (80, 120, 230), 3: (210, 80, 200), 4: (240, 140, 40), 5: (60, 200, 210)}
col = np.array([(150, 150, 150) if k else COL.get(int(g), (255, 0, 0)) for k, g in zip(keep, group)], float)
n = C.face_normals(P, T)
if len(sys.argv) > 6:
    c = np.array([float(x) for x in sys.argv[5].split(',')]); half = float(sys.argv[6]) / 2
else:
    c = (P.min(0) + P.max(0)) / 2; half = (P.max(0) - P.min(0)).max() / 2 * 1.05
S = 520
views = {'front': (np.array([1, 0, 0]), np.array([0, 0, 1])), 'q34': (np.array([0.707, 0, -0.707]), np.array([0.707, 0, 0.707])),
         'side': (np.array([0, 0, -1]), np.array([1, 0, 0])), 'back': (np.array([-1, 0, 0]), np.array([0, 0, -1]))}
sheet = Image.new('RGB', (S * len(views), S), (30, 30, 30))
L = np.array([0.3, 0.6, 0.75]); L /= np.linalg.norm(L)
for k, (name, (right, fwd)) in enumerate(views.items()):
    im = Image.new('RGB', (S, S), (30, 30, 30)); d = ImageDraw.Draw(im)
    up = np.array([0, 1, 0]); Q = P - c
    x = (Q @ right / half * 0.5 + 0.5) * S; y = (0.5 - Q @ up / half * 0.5) * S; depth = Q @ fwd
    fd = depth[T].mean(1); order = np.argsort(fd)
    vis = (n @ fwd) > 0
    lam = 0.35 + 0.65 * np.clip(np.abs(n @ (L[0] * right + L[1] * up + L[2] * fwd)), 0, 1)
    for f in order:
        if not vis[f]:
            continue
        cc = tuple(int(v) for v in col[f] * lam[f])
        d.polygon([(x[i], y[i]) for i in T[f]], fill=cc)
    d.text((6, 6), name, fill=(255, 255, 255)); sheet.paste(im, (k * S, 0))
sheet.save(out); print('VIEW', out)
