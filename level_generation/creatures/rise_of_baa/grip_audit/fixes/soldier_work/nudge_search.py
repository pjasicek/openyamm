#!/usr/bin/env python3
"""Grip fixes, soldier: which way and how far must the left hand move to clear a prop over given frames? The left
hand's skin (moved rigidly, as the arm solve keeps the hand's turn) is tried at offsets on a sphere of directions
(model space, Y up) and several lengths; per offset, the smallest distance to the prop's surface over the frames.
Usage: nudge_search.py <body glb> <prop glb> Clip:t [...]"""
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

m = Model(Glb(sys.argv[1]))
pg = Glb(sys.argv[2])
prim0 = pg.json['meshes'][pg.json['nodes'][0]['mesh']]['primitives'][0]
P0 = pg.accessor(prim0['attributes']['POSITION']).astype(float)
pts = [P0]
for a, b, c_ in pg.accessor(prim0['indices']).astype(int).reshape(-1, 3):
    e1, e2 = P0[b] - P0[a], P0[c_] - P0[a]
    A, B = np.meshgrid(np.linspace(0, 1, int(np.ceil(np.linalg.norm(e1) / 0.003)) + 1),
                       np.linspace(0, 1, int(np.ceil(np.linalg.norm(e2) / 0.003)) + 1), indexing='ij')
    keep = A + B <= 1 + 1e-9
    pts.append(P0[a] + np.outer(A[keep], e1) + np.outer(B[keep], e2))
tree = cKDTree(np.concatenate(pts))
names = [n.get('name') for n in m.glb.json['nodes']]
ni = {n: i for i, n in enumerate(names)}


def under(j, top):
    while j >= 0:
        if j == top:
            return True
        j = m.parent[j]
    return False


LH = [j for j in m.joints if under(j, ni['Bip01 L Hand'])]


def skin(Wf, nodes):
    pal = Wf[m.joints] @ m.inverse_binds
    out = []
    for prim in m.primitives:
        if not prim['skinned']:
            continue
        J, Wt = prim['joints'], prim['weights']
        lead = np.asarray(m.joints)[J[np.arange(len(J)), Wt.argmax(1)]]
        sel = np.isin(lead, nodes)
        Ph = np.c_[prim['positions'][sel], np.ones(int(sel.sum()))]
        acc = np.zeros((len(Ph), 3))
        for i in range(J.shape[1]):
            acc += Wt[sel][:, i:i + 1] * np.einsum('nij,nj->ni', pal[J[sel][:, i]], Ph)[:, :3]
        out.append(acc)
    return np.concatenate(out)


frames = []
for spec in sys.argv[3:]:
    clip, t = spec.split(':')
    W = m.world(m.sample(clip, float(t)))
    frames.append((skin(W, LH), np.linalg.inv(W[ni['Xbase']])))
dirs = []
for el in (-90, -60, -30, 0, 30):
    for az in range(0, 360, 30):
        e, a = np.radians(el), np.radians(az)
        dirs.append(np.array([np.cos(e) * np.cos(a), np.sin(e), np.cos(e) * np.sin(a)]))
        if el == -90:
            break
base = min(float(tree.query(hl @ Si[:3, :3].T + Si[:3, 3])[0].min()) for hl, Si in frames)
print(f'no move: nearest {base * 100:.2f} cm')
for L in (0.03, 0.05, 0.08, 0.12):
    res = []
    for d in dirs:
        v = d * L
        dmin = min(float(tree.query((hl + v) @ Si[:3, :3].T + Si[:3, 3])[0].min()) for hl, Si in frames)
        res.append((dmin, d))
    res.sort(key=lambda r: -r[0])
    print(f'{L * 100:.0f} cm: ' + ' | '.join(f'{np.round(d, 2).tolist()} {dm * 100:.1f}' for dm, d in res[:4]))
