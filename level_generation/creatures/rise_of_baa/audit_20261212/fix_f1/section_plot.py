"""Lane F1: cross-section plot of a hand round its handle: hand skin within +-slab cm of each long finger's root
along the handle axis, drawn in the handle's plane (x distal, y away from the palm), with the handle circle.
Usage: section_plot.py <body glb> <prop glb> <socket> <out png> [--clip Standing] [--t 0] [--side R] [--radius cm]"""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('body')
ap.add_argument('prop')
ap.add_argument('socket')
ap.add_argument('out')
ap.add_argument('--clip', default='Standing')
ap.add_argument('--t', type=float, default=0.0)
ap.add_argument('--side', default='R')
ap.add_argument('--slab', type=float, default=0.6)
ap.add_argument('--title', default='')
a = ap.parse_args()
g = Glb(a.body)
m = Model(g)
names = [n.get('name', '') for n in g.json['nodes']]
ni = {n: i for i, n in enumerate(names)}
pfx = next(p for p in (f'Bip01 {a.side} ', f'B_{a.side}_', f'Bip02 {a.side} ') if p + 'Hand' in ni)
hand = ni[pfx + 'Hand']
fingers = {}
for f in range(5):
    ch = [ni[pfx + f'Finger{f}']]
    while True:
        kids = [k for k in g.json['nodes'][ch[-1]].get('children', []) if names[k].startswith(pfx + f'Finger{f}')]
        if not kids:
            break
        ch.append(kids[0])
    fingers[f] = ch
W = m.world(m.sample(a.clip, a.t))
wrist = W[hand][:3, 3]
kn = np.mean([W[fingers[f][0]][:3, 3] for f in (1, 2, 3, 4)], 0)
h = (kn - wrist) / np.linalg.norm(kn - wrist)
ac = W[fingers[1][0]][:3, 3] - W[fingers[4][0]][:3, 3]
ac -= h * (ac @ h)
ac /= np.linalg.norm(ac)
n = np.cross(ac, h) * (1 if a.side == 'R' else -1)
pm = Model(Glb(a.prop))
P = np.vstack([np.c_[p['positions'], np.ones(len(p['positions']))] for p in pm.primitives])
Pw = (P @ W[ni[a.socket]].T)[:, :3]
near = Pw[np.linalg.norm(Pw - (kn - h * 0.012 + n * 0.02), axis=1) < 0.06]
c = near.mean(0)
u = np.linalg.eigh(np.cov((near - c).T))[1][:, -1]
eh = h - u * (h @ u)
eh /= np.linalg.norm(eh)
en = n - u * (n @ u)
en /= np.linalg.norm(en)
R = float(np.median(np.linalg.norm((near - c) - np.outer((near - c) @ u, u), axis=1)))
pal = W[m.joints] @ m.inverse_binds
jk = {j: k for k, j in enumerate(m.joints)}

cols = {'palm': '#888888', 0: '#d62728', 1: '#1f77b4', 2: '#2ca02c', 3: '#9467bd', 4: '#ff7f0e'}
Xall, dall = [], []
for p in m.primitives:
    if not p['skinned']:
        continue
    X = np.einsum('vij,vj->vi', np.einsum('vk,vkij->vij', p['weights'], pal[p['joints']]),
                  np.c_[p['positions'], np.ones(len(p['positions']))])[:, :3]
    Xall.append(X)
    dall.append(p['joints'][np.arange(len(p['joints'])), p['weights'].argmax(1)])
X = np.vstack(Xall)
dom = np.concatenate(dall)
lab = np.full(len(X), -1, dtype=object)
lab[dom == jk[hand]] = 'palm'
for f, js in fingers.items():
    lab[np.isin(dom, [jk[j] for j in js if j in jk])] = f
d = X - c
s = d @ u
PX, X0, Y0, PW = 30, 8, 6, 14 * 30  # px per cm; panel spans x -8..6, y -6..6
img = Image.new('RGB', (4 * PW, 12 * PX + 40), 'white')
dr = ImageDraw.Draw(img)
dr.text((6, 4), f'{a.title} {a.clip} {a.t}s  x distal (cm, right), y away from palm (up); handle R {R * 100:.2f} cm; '
        'grey palm, blue index, green middle, purple ring, orange little, red thumb, x joints', fill='black')
hexc = {k: tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) for k, v in cols.items()}
for pi, f in enumerate((1, 2, 3, 4)):
    ox = pi * PW

    def to_px(x, y):
        return ox + (x + X0) * PX, 40 + (Y0 - y) * PX
    for gx in range(-8, 7):
        dr.line([to_px(gx, -6), to_px(gx, 6)], fill=(235, 235, 235))
    for gy in range(-6, 7):
        dr.line([to_px(-8, gy), to_px(6, gy)], fill=(235, 235, 235))
    s_f = float((W[fingers[f][0]][:3, 3] - c) @ u)
    k = np.abs(s - s_f) < a.slab / 100
    for key, col in hexc.items():
        kk = k & (lab == key)
        for x, y in zip((d[kk] @ eh) * 100, (d[kk] @ en) * 100):
            px, py = to_px(x, y)
            dr.ellipse([px - 1.5, py - 1.5, px + 1.5, py + 1.5], fill=col)
    for j in fingers[f]:
        q = W[j][:3, 3] - c
        px, py = to_px(q @ eh * 100, q @ en * 100)
        dr.line([px - 4, py - 4, px + 4, py + 4], fill='black', width=2)
        dr.line([px - 4, py + 4, px + 4, py - 4], fill='black', width=2)
    c0 = to_px(-R * 100, R * 100)
    c1 = to_px(R * 100, -R * 100)
    dr.ellipse([c0, c1], outline='black', width=2)
    dr.text((ox + 6, 44), f'finger {f}, slab s {s_f * 100:+.1f} cm', fill='black')
    dr.line([(ox + PW - 1, 40), (ox + PW - 1, 40 + 12 * PX)], fill='black')
img.save(a.out)
print('WROTE', a.out)
