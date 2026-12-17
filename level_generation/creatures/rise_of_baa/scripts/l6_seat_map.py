#!/usr/bin/env python3
"""Lane L6 (servant grip): a map of where a round shaft can sit in a hand, looking along the shaft. The hand's LOD0
skin (hand and finger joints) is projected along the prop's axis (as held now, rigid on its socket) onto the plane
across it; points coloured by joint (hand tan, thumb pink, finger proximal phalanges dark, middle/distal light).
Overlaid: the shaft's present seat (white circle) and the seat centres where a circle of the shaft radius clears
(green) the hand and thumb skin, (cyan) also the proximal phalanges. 1 px = 0.25 mm, 2 mm grid of seats.
Usage: l6_seat_map.py <body glb> <prop glb> <side L|R> <socket> <out png> [--radius 0.0184] [--clip Standing]"""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('body')
ap.add_argument('prop')
ap.add_argument('side')
ap.add_argument('socket')
ap.add_argument('out')
ap.add_argument('--radius', type=float, default=0.0184)
ap.add_argument('--clip', default='Standing')
a = ap.parse_args()
g = Glb(a.body)
m = Model(g)
s = a.side
names = [n.get('name') for n in g.json['nodes']]
ni = {n: i for i, n in enumerate(names)}
jn = [names[j] for j in m.joints]
W = m.world(m.sample(a.clip, 0.0))
pr = next(k for k, p in enumerate(m.primitives) if p['skinned'])
P = m.skinned_positions(W)[pr][0]
J, Wt = m.primitives[pr]['joints'], m.primitives[pr]['weights']
dom = np.array([jn[j] for j in J[np.arange(len(P)), Wt.argmax(1)]])
fp = f'B_{s}_Finger'
hand = dom == f'B_{s}_Hand'
thumb = np.char.startswith(dom.astype(str), f'{fp}0')
prox = np.isin(dom, [f'{fp}{i}' for i in (1, 2, 3, 4)])
outer = np.char.startswith(dom.astype(str), fp) & ~thumb & ~prox
pg = Glb(a.prop)
pv = pg.accessor(pg.json['meshes'][0]['primitives'][0]['attributes']['POSITION']).astype(float)
Sm = W[ni[a.socket]]
u = Sm[:3, :3] @ np.array([0, 1.0, 0])
u /= np.linalg.norm(u)
c0 = Sm[:3, 3]
fist = P[hand | thumb | prox | outer]
cen = fist.mean(0)
c0 = c0 + u * ((cen - c0) @ u)          # the shaft axis point level with the fist centre
b1 = np.cross(u, [1.0, 0, 0] if abs(u[0]) < 0.9 else [0, 1.0, 0])
b1 /= np.linalg.norm(b1)
b2 = np.cross(u, b1)
sel = hand | thumb | prox | outer
sel &= np.linalg.norm(P - cen, axis=1) < 0.15
X = P - cen
X2 = np.c_[X @ b1, X @ b2]
S, px = 640, 0.00025
im = Image.new('RGB', (S, S), (30, 30, 30))
d = ImageDraw.Draw(im)
to = lambda v: (S / 2 + v[0] / px, S / 2 - v[1] / px)  # noqa: E731
for mask, col in ((hand, (200, 160, 130)), (thumb, (235, 120, 150)), (prox, (150, 110, 60)), (outer, (240, 220, 160))):
    for v in X2[mask & sel]:
        x, y = to(v)
        d.point((x, y), fill=col)
        d.ellipse([x - 1, y - 1, x + 1, y + 1], fill=col)
R = a.radius
for clear, col in (((hand | thumb) & sel, (0, 200, 0)), ((hand | thumb | prox) & sel, (0, 220, 255))):
    Y = X2[clear]
    for ox in np.arange(-0.07, 0.0701, 0.002):
        for oy in np.arange(-0.07, 0.0701, 0.002):
            if np.linalg.norm(Y - [ox, oy], axis=1).min() >= R:
                inside_c = np.linalg.norm(X2[sel] - [ox, oy], axis=1).min() < 0.03     # near the hand only
                if inside_c:
                    x, y = to((ox, oy))
                    d.point((x, y), fill=col)
c2 = np.array([(c0 - cen) @ b1, (c0 - cen) @ b2])
x, y = to(c2)
d.ellipse([x - R / px, y - R / px, x + R / px, y + R / px], outline=(255, 255, 255))
d.text((6, 6), f'along the shaft; 1 px = {px * 1000} mm; white: the seat now; green/cyan dots: clear seats', fill=(255, 255, 0))
d.text((6, 20), 'tan hand, pink thumb, brown proximal phalanges, cream middle/distal', fill=(255, 255, 0))
im.save(a.out)
print('wrote', a.out, 'seat now (b1, b2) cm', (c2 * 100).round(2))
