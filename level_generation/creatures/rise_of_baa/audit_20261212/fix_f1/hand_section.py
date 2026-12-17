"""Lane F1 diagnostic: the hand's finger joints and finger skin in the handle's cross-section frame at one clip time.
x = distal (toward the knuckles), y = palmar (away from the palm, the handle's front), cm from the handle axis.
Usage: hand_section.py <body glb> <prop glb> <socket> [clip] [t] [--side R]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

body, propp, sock = sys.argv[1:4]
clip = sys.argv[4] if len(sys.argv) > 4 else 'Standing'
t = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0
side = 'L' if '--side' in sys.argv and sys.argv[sys.argv.index('--side') + 1] == 'L' else 'R'
g = Glb(body)
m = Model(g)
names = [n.get('name', '') for n in g.json['nodes']]
ni = {n: i for i, n in enumerate(names)}
W = m.world(m.sample(clip, t))
pfx = next(p for p in (f'Bip01 {side} ', f'B_{side}_', f'Bip02 {side} ') if p + 'Hand' in ni)
hand = ni[pfx + 'Hand']
fingers = {}
for f in range(5):
    root = ni[pfx + f'Finger{f}']
    ch = [root]
    while True:
        kids = [k for k in g.json['nodes'][ch[-1]].get('children', []) if names[k].startswith(pfx + f'Finger{f}')]
        if not kids:
            break
        ch.append(kids[0])
    fingers[f] = ch
wrist = W[hand][:3, 3]
kn = np.mean([W[fingers[f][0]][:3, 3] for f in (1, 2, 3, 4)], 0)
h = kn - wrist
h /= np.linalg.norm(h)
a = W[fingers[1][0]][:3, 3] - W[fingers[4][0]][:3, 3]
a -= h * (a @ h)
a /= np.linalg.norm(a)
n = np.cross(a, h) * (1 if side == 'R' else -1)
pg = Glb(propp)
pm = Model(pg)
P = np.vstack([np.c_[p['positions'], np.ones(len(p['positions']))] for p in pm.primitives])
S = W[ni[sock]]
Pw = (P @ S.T)[:, :3]
near = Pw[np.linalg.norm(Pw - (kn - h * 0.012 + n * 0.02), axis=1) < 0.06]
c = near.mean(0)
u = np.linalg.eigh(np.cov((near - c).T))[1][:, -1]
eh = h - u * (h @ u)
eh /= np.linalg.norm(eh)
en = n - u * (n @ u)
en /= np.linalg.norm(en)
r = np.linalg.norm((near - c) - np.outer((near - c) @ u, u), axis=1)
print(f'{clip} {t}: handle R ~ {np.median(r) * 100:.2f} cm, axis vs across {np.degrees(np.arccos(abs(u @ a))):.1f} deg')


def xy(p):
    d = p - c
    return f'({d @ eh * 100:+6.2f},{d @ en * 100:+6.2f}) s{d @ u * 100:+5.1f}'


print('wrist', xy(wrist), ' knuckle centroid', xy(kn))
for f, js in fingers.items():
    pts = [W[j][:3, 3] for j in js]
    tip = pts[-1] + (pts[-1] - pts[-2]) * 0.8
    print(f'finger{f}', ' '.join(xy(p) for p in pts), ' tip', xy(tip))
# palm skin height: hand-weighted vertices
prims = [p for p in m.primitives if p['skinned']]
pal = W[m.joints] @ m.inverse_binds
jk = {j: k for k, j in enumerate(m.joints)}
for p in prims:
    X = np.einsum('vij,vj->vi', np.einsum('vk,vkij->vij', p['weights'], pal[p['joints']]),
                  np.c_[p['positions'], np.ones(len(p['positions']))])[:, :3]
    dom = p['joints'][np.arange(len(p['joints'])), p['weights'].argmax(1)]
    for f, js in fingers.items():
        sel = np.isin(dom, [jk[j] for j in js if j in jk])
        if not sel.any():
            continue
        d = X[sel] - c
        s = d @ u
        x, y = d @ eh, d @ en
        rr = np.hypot(x, y)
        ang = np.degrees(np.arctan2(y, x))
        print(f'  skin f{f}: n {sel.sum():4d} r min {rr.min() * 100:5.2f} p10 {np.percentile(rr, 10) * 100:5.2f} '
              f'| ang range {np.percentile(ang, 5):+5.0f}..{np.percentile(ang, 95):+5.0f} | s {s.min() * 100:+5.1f}..{s.max() * 100:+5.1f}')
    sel = dom == jk[hand]
    d = X[sel] - c
    box = np.abs(d @ u) < 0.04
    print(f'  palm skin y (front) along handle: below-axis p90 {np.percentile((d @ en)[box & (np.abs(d @ eh) < 0.02)], 90) * 100:+5.2f} cm')
    break
