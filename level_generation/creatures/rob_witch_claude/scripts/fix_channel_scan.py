#!/usr/bin/env python3
"""Where is there room for the wand inside the fist? (fix lane rob_fix_anim, 2026-12-12.) On a GLB with the wand on its
socket (names mirrored so the holding hand is 'Bip01 R'), at --clip t=0: move the wand's axis by (d_palmar, d_fwd) cm
in the hand frame (palmar normal of the knuckle line, wrist -> knuckles) over a grid and report, per offset, the
deepest skin inside the cylinder (radius --radius, within --half cm of the fist centre along the axis) for the palm
(hand bone) and each finger chain (dominant bone). With --fingers-open, only the palm and proximal phalanges count
(the middle and distal phalanges would be re-solved round the wand).

    fix_channel_scan.py <glb> <prop glb> <node> --radius 0.0073 [--half 4] [--clip Standing]"""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

ap = argparse.ArgumentParser(); ap.add_argument('glb'); ap.add_argument('prop'); ap.add_argument('node')
ap.add_argument('--radius', type=float, required=True); ap.add_argument('--half', type=float, default=4.0)
ap.add_argument('--clip', default='Standing'); ap.add_argument('--fingers-open', action='store_true')
a = ap.parse_args()
g = Glb(Path(a.glb)); m = Model(g)
names = [n.get('name') or '' for n in g.json['nodes']]; ni = {n: i for i, n in enumerate(names)}
jn = np.array([names[j] for j in m.joints])
W = m.world(m.sample(a.clip, 0.0)); pal = W[m.joints] @ m.inverse_binds
X, D = [], []
for p in m.primitives:
    if not p['skinned']: continue
    hp = np.c_[p['positions'], np.ones(len(p['positions']))]
    X.append(np.einsum('vk,vkij,vj->vi', p['weights'], pal[p['joints']], hp)[:, :3])
    D.append(jn[p['joints'][np.arange(len(hp)), p['weights'].argmax(1)]])
X = np.vstack(X); D = np.concatenate(D)
pm = Model(Glb(Path(a.prop))); Wp = pm.world({})
Q = np.vstack([(np.c_[pr['positions'], np.ones(len(pr['positions']))] @ Wp[pr['node']].T) for pr in pm.primitives])
Q = (Q @ W[ni[a.node]].T)[:, :3]


def unit(v): return v / np.linalg.norm(v)


pre = 'Bip01 R '
wrist = W[ni[pre + 'Hand']][:3, 3]
roots = [W[ni[pre + f + '1']][:3, 3] for f in ('Index', 'Middle', 'Ring', 'Pinky')]
kn = np.mean(roots, 0); h = unit(kn - wrist); acr = unit(roots[0] - roots[3]); acr = unit(acr - h * (acr @ h))
n = unit(np.cross(acr, h))
c0 = Q.mean(0); u = np.linalg.eigh(np.cov((Q - c0).T))[1][:, -1]
s_k = (kn - c0) @ u
C = c0 + u * s_k
if (C - kn) @ n < 0: n = -n
side = unit(n - u * (n @ u)); fw = unit(h - u * (h @ u) - side * (h @ side))
groups = {'palm': D == pre + 'Hand'}
for f in ('Index', 'Middle', 'Ring', 'Pinky', 'Thumb'):
    ks = (1,) if a.fingers_open and f != 'Thumb' else (1, 2, 3)
    groups[f] = np.isin(D, [pre + f'{f}{k}' for k in ks])
print(f'wand centre now {((C - kn) @ side) * 100:+.2f} cm palmar, {((C - kn) @ fw) * 100:+.2f} cm distal of the knuckle '
      f'centroid; R {a.radius * 100:.2f} cm')
print('dpalm dfwd | ' + ' '.join(f'{k:>6}' for k in groups))
for dp in np.arange(0.0, -3.01, -0.25):
    for df in np.arange(-1.5, 1.51, 0.5):
        Cn = C + side * dp / 100 + fw * df / 100
        v = X - Cn; s = v @ u; r = np.linalg.norm(v - np.outer(s, u), axis=1)
        on = np.abs(s) < a.half / 100
        row = []
        for k, gm in groups.items():
            sel = gm & on
            row.append(max(0.0, float((a.radius - r[sel]).max())) * 100 if sel.any() else 0.0)
        print(f'{dp:+5.2f} {df:+5.2f} | ' + ' '.join(f'{v:6.2f}' for v in row))
