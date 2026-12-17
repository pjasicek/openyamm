#!/usr/bin/env python3
"""Lane L6 (servant grip): flat-shaded bind-pose render of the hand skin alone (the small-triangle connected part of
the hand-weighted skin, l6_hand_parts.py; the sleeve flaps left out), in the hand frame (acr = little -> index MCP,
fwd = hand -> MCP centroid, nrm = acr x fwd), from six directions, with the finger bone heads (red, thumb magenta)
and optional labelled bind-space points. Colour: tan, or by dominant joint when the skin has finger weights.
Usage: l6_hand_part_render.py <body glb> <side L|R> <out png> [--pts "label:x,y,z;..."] [--size 420]"""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('glb')
ap.add_argument('side')
ap.add_argument('out')
ap.add_argument('--pts', default='')
ap.add_argument('--size', type=int, default=420)
a = ap.parse_args()
g = Glb(a.glb)
m = Model(g)
s = a.side
names = [n.get('name') for n in g.json['nodes']]
jn = [names[j] for j in m.joints]
bind = np.linalg.inv(m.inverse_binds.astype(float))
head = lambda n: bind[jn.index(n)][:3, 3]  # noqa: E731
H = head(f'B_{s}_Hand')
mcp = np.array([head(f'B_{s}_Finger{i}') for i in (1, 2, 3, 4)])
kn = mcp.mean(0)
fwd = (kn - H) / np.linalg.norm(kn - H)
acr = mcp[0] - mcp[3]
acr -= fwd * (acr @ fwd)
acr /= np.linalg.norm(acr)
nrm = np.cross(acr, fwd)
F = np.stack([acr, fwd, nrm])             # bind -> hand frame rows
p = next(pr for pr in m.primitives if pr['skinned'])
hj = jn.index(f'B_{s}_Hand')
fj = {jn.index(n): n for n in jn if n.startswith(f'B_{s}_Hand') or n.startswith(f'B_{s}_Finger')}
w = np.where(np.isin(p['joints'], list(fj)), p['weights'], 0).sum(1)
X = p['positions']
key = np.round(X / 1e-4).astype(np.int64)
_, inv = np.unique(key, axis=0, return_inverse=True)
inv = inv.ravel()
tri_all = p['triangles'][(w[p['triangles']] > 0).all(1)]
T = inv[tri_all]
nU = inv.max() + 1
UX = np.zeros((nU, 3))
UX[inv] = X
area = 0.5 * np.linalg.norm(np.cross(UX[T[:, 1]] - UX[T[:, 0]], UX[T[:, 2]] - UX[T[:, 0]]), axis=1)
e = np.r_[T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]
n, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(nU, nU)), directed=False)
best = min(set(lab[T[:, 0]]), key=lambda c: area[lab[T[:, 0]] == c].mean())
keep = lab[T[:, 0]] == best
tri = tri_all[keep]
dom = p['joints'][np.arange(len(X)), p['weights'].argmax(1)]
hues = {0: (235, 120, 150), 1: (240, 200, 80), 2: (120, 220, 120), 3: (100, 170, 240), 4: (200, 120, 240)}
col = np.zeros((len(X), 3))
for k in range(len(X)):
    nm = jn[dom[k]]
    col[k] = hues[int(nm[len(f'B_{s}_Finger')])] if nm.startswith(f'B_{s}_Finger') else (190, 150, 120)
L = (X - H) @ F.T
pts = []
for item in filter(None, a.pts.split(';')):
    lb, v = item.split(':')
    pts.append((lb, (np.array([float(x) for x in v.split(',')]) - H) @ F.T))
bones = [(nm, (head(nm) - H) @ F.T) for nm in jn if nm.startswith(f'B_{s}_Finger')]
views = {'from +nrm': (0, 1, 2, 1), 'from -nrm': (0, 1, 2, -1), 'from +acr': (2, 1, 0, 1), 'from -acr': (2, 1, 0, -1),
         'from tips (+fwd)': (0, 2, 1, 1), 'from wrist (-fwd)': (0, 2, 1, -1)}
S = a.size
lo, hi = L[tri.ravel()].min(0), L[tri.ravel()].max(0)
cen = (lo + hi) / 2
span = (hi - lo).max() * 1.08
sheet = Image.new('RGB', (S * 3, (S + 20) * 2), (30, 30, 30))
for vi, (vn, (ax, ay, az, sg)) in enumerate(views.items()):
    img = np.full((S, S, 3), (92, 95, 101), np.uint8)
    zb = np.full((S, S), -1e9)
    sx = -sg if az != 1 else 1          # mirror x when looking from the negative side so the view is not flipped
    px = (sx * (L[:, ax] - cen[ax])) / span * S + S / 2
    py = S / 2 - (L[:, ay] - cen[ay]) / span * S
    zz = sg * L[:, az]
    for t in tri:
        xs, ys, zs = px[t], py[t], zz[t]
        q = np.c_[xs, -ys, zs]
        nn = np.cross(q[1] - q[0], q[2] - q[0])
        shade = 0.35 + 0.65 * abs(nn[2]) / max(np.linalg.norm(nn), 1e-12)
        x0, x1 = int(max(np.floor(xs.min()), 0)), int(min(np.ceil(xs.max()), S - 1))
        y0, y1 = int(max(np.floor(ys.min()), 0)), int(min(np.ceil(ys.max()), S - 1))
        if x1 < x0 or y1 < y0:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        den = (ys[1] - ys[2]) * (xs[0] - xs[2]) + (xs[2] - xs[1]) * (ys[0] - ys[2])
        if abs(den) < 1e-9:
            continue
        w0 = ((ys[1] - ys[2]) * (gx - xs[2]) + (xs[2] - xs[1]) * (gy - ys[2])) / den
        w1 = ((ys[2] - ys[0]) * (gx - xs[2]) + (xs[0] - xs[2]) * (gy - ys[2])) / den
        w2 = 1 - w0 - w1
        ins = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
        z = w0 * zs[0] + w1 * zs[1] + w2 * zs[2]
        sub = zb[y0:y1 + 1, x0:x1 + 1]
        upd = ins & (z > sub)
        sub[upd] = z[upd]
        img[y0:y1 + 1, x0:x1 + 1][upd] = (col[t].mean(0) * shade).astype(np.uint8)
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    P2 = lambda v: (sx * (v[ax] - cen[ax]) / span * S + S / 2, S / 2 - (v[ay] - cen[ay]) / span * S)  # noqa: E731
    for nm, v in bones:
        x, y = P2(v)
        c = (255, 0, 255) if nm[len(f'B_{s}_Finger')] == '0' else (255, 40, 40)
        d.rectangle([x - 2, y - 2, x + 2, y + 2], fill=c)
    for lb, v in pts:
        x, y = P2(v)
        d.ellipse([x - 4, y - 4, x + 4, y + 4], outline=(255, 255, 0))
        d.text((x + 5, y - 5), lb, fill=(255, 255, 0))
    sheet.paste(im, ((vi % 3) * S, (vi // 3) * (S + 20) + 20))
    ImageDraw.Draw(sheet).text(((vi % 3) * S + 6, (vi // 3) * (S + 20) + 4),
                               f'{vn}  (x {"acr nrm acr nrm acr acr".split()[vi]})', fill=(255, 255, 0))
sheet.save(a.out)
print('wrote', a.out)
