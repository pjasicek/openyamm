#!/usr/bin/env python3
"""Grip fixes, soldier: the glaive blade's normal (towards the left hand) against the arm's reach direction,
per clip time (is the way off the blade outward, where the arm cannot reach?). Usage: blade_dir_probe.py <body glb>
<glaive glb> Clip:t [...]"""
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
    S = W[ni['Xbase']]
    Si = np.linalg.inv(S)
    hl = skin(W, LH) @ Si[:3, :3].T + Si[:3, 3]
    side = np.sign(np.median((hl - cb) @ nb))
    n_w = S[:3, :3] @ (nb * side)
    n_w /= np.linalg.norm(n_w)
    sh = W[ni['Bip01 L UpperArm']][:3, 3]
    hand = W[ni['Bip01 L Hand']][:3, 3]
    u_r = (hand - sh) / np.linalg.norm(hand - sh)
    fore = W[ni['Bip01 L Forearm']][:3, 3]
    L = np.linalg.norm(fore - sh) + np.linalg.norm(hand - fore)
    print(f'{clip} {float(t):.3f}: blade normal to the hand side {np.round(n_w, 2).tolist()} | shoulder-hand '
          f'{np.round(u_r, 2).tolist()} reach {np.linalg.norm(hand - sh) / L:.2f} | normal . out {n_w @ u_r:+.2f} '
          f'| normal . up {n_w[2]:+.2f} {n_w[1]:+.2f}')
