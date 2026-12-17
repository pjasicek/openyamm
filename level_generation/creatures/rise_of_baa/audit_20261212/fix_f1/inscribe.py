"""Lane F1: where does a held handle sit best inside a fixed fist? Grid over handle-centre offsets in the hand frame
(fwd toward the knuckles, palmar away from the palm, cm; the handle's direction kept), each scored on the posed skin of
the hand and fingers at one clip time: pen = deepest skin inside the handle cylinder (grip span along the axis),
ring = share of 10-degree bins round the axis holding skin within R-0.2 .. R+1.2 cm (between the outer finger roots),
front = the same share over 40-140 deg (the front, away from the palm, as grip_audit_gate.py's front cover).
Usage: inscribe.py <body glb> <prop glb> <socket> [--side R] [--clip Standing] [--grip -0.075,0.085] [--max-pen 0.2]"""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('body')
ap.add_argument('prop')
ap.add_argument('socket')
ap.add_argument('--side', default='R')
ap.add_argument('--clip', default='Standing')
ap.add_argument('--grip', default='-0.075,0.085')
ap.add_argument('--max-pen', type=float, default=0.2)
ap.add_argument('--top', type=int, default=12)
a = ap.parse_args()
g = Glb(a.body)
m = Model(g)
names = [n.get('name', '') for n in g.json['nodes']]
ni = {n: i for i, n in enumerate(names)}
pfx = next(p for p in (f'Bip01 {a.side} ', f'B_{a.side}_', f'Bip02 {a.side} ') if p + 'Hand' in ni)
hand = ni[pfx + 'Hand']
fj = [j for j in range(len(names)) if names[j].startswith(pfx + 'Finger')]
W = m.world(m.sample(a.clip, 0.0))
roots = {f: ni[pfx + f'Finger{f}'] for f in range(5)}
wrist = W[hand][:3, 3]
kn = np.mean([W[roots[f]][:3, 3] for f in (1, 2, 3, 4)], 0)
h = (kn - wrist) / np.linalg.norm(kn - wrist)
ac = W[roots[1]][:3, 3] - W[roots[4]][:3, 3]
ac -= h * (ac @ h)
ac /= np.linalg.norm(ac)
n = np.cross(ac, h) * (1 if a.side == 'R' else -1)
pm = Model(Glb(a.prop))
P = pm.primitives[0]['positions'].astype(float)
near = P[np.linalg.norm(P, axis=1) < 0.12]
c_loc = near.mean(0)
u_loc = np.linalg.eigh(np.cov((near - c_loc).T))[1][:, -1]
if u_loc[1] < 0:
    u_loc = -u_loc
S = W[ni[a.socket]]
C0 = S[:3, :3] @ c_loc + S[:3, 3]
u = S[:3, :3] @ u_loc
u /= np.linalg.norm(u)
s0, s1 = (float(x) for x in a.grip.split(','))
v_ = P - c_loc
R = float(np.median(np.linalg.norm(v_ - np.outer(v_ @ u_loc, u_loc), axis=1)[(v_ @ u_loc > s0) & (v_ @ u_loc < s1)]))
pal = W[m.joints] @ m.inverse_binds
jk = {j: k for k, j in enumerate(m.joints)}
keep = {jk[j] for j in [hand] + fj if j in jk}
Xs = []
for p in m.primitives:
    if not p['skinned']:
        continue
    dom = p['joints'][np.arange(len(p['joints'])), p['weights'].argmax(1)]
    k = np.isin(dom, list(keep))
    if k.any():
        Xs.append(np.einsum('vij,vj->vi', np.einsum('vk,vkij->vij', p['weights'][k], pal[p['joints'][k]]),
                            np.c_[p['positions'][k], np.ones(k.sum())])[:, :3])
X = np.vstack(Xs)
eh = h - u * (h @ u)
eh /= np.linalg.norm(eh)
en = n - u * (n @ u)
en /= np.linalg.norm(en)
sr = sorted(float((W[roots[f]][:3, 3] - C0) @ u) for f in (1, 4))
print(f'handle R {R * 100:.2f} cm; current centre at knuckle frame fwd {(C0 - kn) @ h * 100:+.2f} '
      f'palmar {(C0 - kn) @ n * 100:+.2f} cm; finger roots along the axis {sr[0] * 100:+.1f}..{sr[1] * 100:+.1f}')
rows = []
for df in np.arange(-1.0, 3.01, 0.25):
    for dp in np.arange(-2.0, 1.51, 0.25):
        C = C0 + h * df / 100 + n * dp / 100
        d = X - C
        s = d @ u
        x, y = d @ eh, d @ en
        r = np.hypot(x, y)
        on = (s >= s0) & (s <= s1)
        pen = float(np.clip(R - r[on], 0, None).max(initial=0)) * 100
        band = (s >= sr[0]) & (s <= sr[1]) & (r > R - 0.002) & (r < R + 0.012)
        ang = np.degrees(np.arctan2(y[band], x[band])) % 360
        bins = np.zeros(36, bool)
        bins[(ang // 10).astype(int) % 36] = True
        front = bins[4:14].mean() * 100
        rows.append((df, dp, pen, bins.mean() * 100, front))
ok = [r_ for r_ in rows if r_[2] <= a.max_pen]
print(f'{len(ok)} of {len(rows)} offsets within {a.max_pen} cm penetration; best by ring, then front:')
for r_ in sorted(ok, key=lambda r_: (-r_[3], -r_[4]))[:a.top]:
    print(f'  fwd {r_[0]:+.2f} palmar {r_[1]:+.2f}: pen {r_[2]:.2f} ring {r_[3]:5.1f} % front {r_[4]:5.1f} %')
print('current:', [f'{x:.2f}' for x in next(r_ for r_ in rows if abs(r_[0]) < 1e-9 and abs(r_[1]) < 1e-9)])
