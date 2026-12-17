#!/usr/bin/env python3
"""Grip fixes, soldier: does the left hand cross the glaive's blade (a thin plate, where the nearest-point distance
cannot tell touching from passing through)? Per clip time: the left-hand skin vertices whose projection falls on the
blade (nearest blade point within 0.4 cm of the projection), split by side of the blade plane; both sides = crossing.
Usage: blade_side_probe.py <body glb> <glaive glb> Clip:t [...]"""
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
c = P0.mean(0)
u = np.linalg.eigh(np.cov((P0 - c).T))[1][:, -1]
for _ in range(4):
    v = P0 - c
    thin = np.linalg.norm(v - np.outer(v @ u, u), axis=1) < 0.03
    c = P0[thin].mean(0)
    u_new = np.linalg.eigh(np.cov((P0[thin] - c).T))[1][:, -1]
    u = u_new if u_new @ u >= 0 else -u_new
v = P - c
blade = P[np.linalg.norm(v - np.outer(v @ u, u), axis=1) > 0.04]
cb = blade.mean(0)
ev, evec = np.linalg.eigh(np.cov((blade - cb).T))
nb = evec[:, 0]  # the plate's normal
print(f'blade points {len(blade)}, thickness spread {np.sqrt(ev[0]) * 100:.2f} cm, plane spread '
      f'{np.sqrt(ev[1]) * 100:.1f} x {np.sqrt(ev[2]) * 100:.1f} cm')
tree = cKDTree(blade)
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


for spec in sys.argv[3:]:
    clip, t = spec.split(':')
    W = m.world(m.sample(clip, float(t)))
    Si = np.linalg.inv(W[ni['Xbase']])
    hl = skin(W, LH) @ Si[:3, :3].T + Si[:3, 3]
    sd = (hl - cb) @ nb
    proj = hl - np.outer(sd, nb)
    dproj, _ = tree.query(proj)
    on = dproj < 0.004
    near = on & (np.abs(sd) < 0.05)
    pos, neg = int((sd[near] > 0).sum()), int((sd[near] < 0).sum())
    d, _ = tree.query(hl)
    side = 'CROSSING' if pos and neg else 'one side'
    print(f'{clip} {float(t):.3f}: skin over the blade {int(near.sum())} (+{pos} / -{neg}) {side}; nearest '
          f'{d.min() * 100:.2f} cm; plane distance of those {np.abs(sd[near]).min() * 100 if near.any() else -1:.2f} cm')
