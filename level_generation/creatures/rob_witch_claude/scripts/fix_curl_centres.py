#!/usr/bin/env python3
"""Where does the grafted fist's own curl put a handle? (fix lane rob_fix_anim, 2026-12-12.) Per finger, the circle
through its MCP, PIP and DIP joints and the fingertip (the DIP plus 0.8 x the middle bone, as the gate extrapolates),
fitted in the finger's plane: centre and radius, in the hand frame (cm palmar of the knuckle centroid, cm towards the
knuckles from it, cm across towards the index). A finger wrapped round a handle has its joints on a circle about the
handle's axis, so the mean centre is the handle line the fist was modelled round. Also prints the wand's line.

    fix_curl_centres.py <glb> <prop glb> <node> [--hand 'Bip01 R '] [--clip Standing]"""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

ap = argparse.ArgumentParser(); ap.add_argument('glb'); ap.add_argument('prop'); ap.add_argument('node')
ap.add_argument('--hand', default='Bip01 R '); ap.add_argument('--clip', default='Standing')
a = ap.parse_args()
g = Glb(Path(a.glb)); m = Model(g)
names = [n.get('name') or '' for n in g.json['nodes']]; ni = {n: i for i, n in enumerate(names)}
W = m.world(m.sample(a.clip, 0.0)); pre = a.hand
J = lambda n: W[ni[pre + n]][:3, 3]  # noqa: E731


def unit(v): return v / np.linalg.norm(v)


wrist = J('Hand'); roots = [J(f + '1') for f in ('Index', 'Middle', 'Ring', 'Pinky')]
kn = np.mean(roots, 0); h = unit(kn - wrist); acr = unit(roots[0] - roots[3]); acr = unit(acr - h * (acr @ h))
n = unit(np.cross(acr, h))
pm = Model(Glb(Path(a.prop))); Wp = pm.world({})
Q = np.vstack([(np.c_[pr['positions'], np.ones(len(pr['positions']))] @ Wp[pr['node']].T) for pr in pm.primitives])
Q = (Q @ W[ni[a.node]].T)[:, :3]
c0 = Q.mean(0); u = np.linalg.eigh(np.cov((Q - c0).T))[1][:, -1]
C = c0 + u * ((kn - c0) @ u)
if (C - kn) @ n < 0: n = -n


def hf(p): d = p - kn; return f'palmar {d @ n * 100:+5.2f} fwd {d @ h * 100:+5.2f} across {d @ acr * 100:+5.2f}'


print('wand line at knuckles :', hf(C), f'(axis . across {abs(u @ acr):.2f})')
cs = []
for f in ('Index', 'Middle', 'Ring', 'Pinky'):
    p = [J(f + '1'), J(f + '2'), J(f + '3')]
    p.append(p[2] + 0.8 * (p[2] - p[1]))
    P = np.array(p); c = P.mean(0)
    _, _, vt = np.linalg.svd(P - c); e1, e2 = vt[0], vt[1]
    xy = np.c_[(P - c) @ e1, (P - c) @ e2]
    A_ = np.c_[2 * xy, np.ones(len(xy))]; b = (xy ** 2).sum(1)
    sol = np.linalg.lstsq(A_, b, rcond=None)[0]
    cc = c + sol[0] * e1 + sol[1] * e2; rad = np.sqrt(sol[2] + sol[0] ** 2 + sol[1] ** 2)
    v = cc - C; dist = np.linalg.norm(v - u * (v @ u))
    cs.append(cc)
    print(f'{f:6s} curl centre {hf(cc)}  radius {rad * 100:4.2f} cm  centre to wand axis {dist * 100:4.2f} cm')
cm = np.mean(cs, 0)
print('mean curl centre      :', hf(cm))
