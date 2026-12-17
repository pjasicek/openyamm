#!/usr/bin/env python3
"""Grip fixes: at given clip times, the nearest left-hand skin vertex to a prop's surface (points 3 mm apart on its
triangles; socket Xbase) and to the right hand and forearm skin, in cm, with where along the prop it is (s from the
prop's own centre, its radius there). near_probe_vertices.py is the first version (prop vertices only: a long shaft
has them only at its ends). Usage: near_probe.py <body glb> <prop glb> Clip:t [Clip:t ...]"""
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
P = np.concatenate(pts)
names = [n.get('name') for n in m.glb.json['nodes']]
ni = {n: i for i, n in enumerate(names)}


def under(j, top):
    while j >= 0:
        if j == top:
            return True
        j = m.parent[j]
    return False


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


LH = [j for j in m.joints if under(j, ni['Bip01 L Hand'])]
RA = [j for j in m.joints if under(j, ni['Bip01 R Hand'])] + [ni['Bip01 R Forearm']]
c = P0.mean(0)
u = np.linalg.eigh(np.cov((P0 - c).T))[1][:, -1]
tree = cKDTree(P)
for spec in sys.argv[3:]:
    clip, t = spec.split(':')
    W = m.world(m.sample(clip, float(t)))
    S = W[ni['Xbase']]
    Si = np.linalg.inv(S)
    hl = skin(W, LH)
    d, jj = tree.query(hl @ Si[:3, :3].T + Si[:3, 3])
    j = int(jj[int(np.argmin(d))])
    s = float((P[j] - c) @ u)
    r = float(np.linalg.norm((P[j] - c) - u * s))
    ra = skin(W, RA)
    d2 = np.linalg.norm(hl[::2, None, :] - ra[None, ::2, :], axis=2)
    print(f'{clip} {float(t):.3f}: L hand to prop {d.min() * 100:.2f} cm (prop s {s:+.3f} r {r * 100:.1f} cm) | '
          f'L hand to R hand/forearm {d2.min() * 100:.2f} cm')
