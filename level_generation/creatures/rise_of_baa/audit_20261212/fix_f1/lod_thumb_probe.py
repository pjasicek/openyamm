#!/usr/bin/env python3
"""Lane F1 probe: per LOD mesh, the nearest skin of the vertices dominated by a joint group (default the right thumb,
'^Bip01 R Finger0') to the held prop's surface inside the gates.json grip bounds (prop node space), at one clip time:
a quick stand-in for run_gates' grip_gap_mm rows of LOD1-3 (their triangles sampled 4 mm apart).
Usage: lod_thumb_probe.py <body glb> <prop glb> <socket> --bounds x0,y0,z0,x1,y1,z1 [--joints REGEX] [--clip Standing]"""
import argparse
import re
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('body')
ap.add_argument('prop')
ap.add_argument('socket')
ap.add_argument('--bounds', required=True)
ap.add_argument('--joints', default=r'^Bip01 R Finger0')
ap.add_argument('--clip', default='Standing')
ap.add_argument('--t', type=float, default=0.0)
args = ap.parse_args()
g = Glb(args.body)
m = Model(g)
names = [n.get('name', '') for n in g.json['nodes']]
W = m.world(m.sample(args.clip, args.t))
skin = g.json['skins'][0]
joints = skin['joints']
ibm = g.accessor(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
pal = W[joints] @ ibm
grp = np.array([bool(re.search(args.joints, names[j])) for j in joints])
b = np.array([float(x) for x in args.bounds.split(',')]).reshape(2, 3)
pg = Glb(args.prop)
pts = []
for mesh in pg.json['meshes'][:1]:
    for pr in mesh['primitives']:
        P = pg.accessor(pr['attributes']['POSITION'])[:, :3].astype(float)
        I = pg.accessor(pr['indices']).astype(int).reshape(-1, 3)
        for tri in I:
            a, c, d = P[tri]
            n = max(2, int(max(np.linalg.norm(c - a), np.linalg.norm(d - a)) / 0.004) + 1)
            u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n))
            k = (u + v) <= 1
            pts.append(a + u[k][:, None] * (c - a) + v[k][:, None] * (d - a))
Pp = np.concatenate(pts)
Pp = Pp[np.all((Pp >= b[0]) & (Pp <= b[1]), axis=1)]
S = W[names.index(args.socket)]
Pw = Pp @ S[:3, :3].T + S[:3, 3]
tree = cKDTree(Pw)
for ni, node in enumerate(g.json['nodes']):
    if 'mesh' not in node or 'skin' not in node:
        continue
    mesh = g.json['meshes'][node['mesh']]
    best = None
    for pr in mesh['primitives']:
        P = g.accessor(pr['attributes']['POSITION'])[:, :3].astype(float)
        J = g.accessor(pr['attributes']['JOINTS_0']).astype(int)
        Wt = g.accessor(pr['attributes']['WEIGHTS_0'])
        dom = J[np.arange(len(J)), Wt.argmax(1)]
        sel = grp[dom]
        if not sel.any():
            continue
        M = np.einsum('vk,vkij->vij', Wt[sel], pal[J[sel]])
        X = np.einsum('vij,vj->vi', M, np.c_[P[sel], np.ones(sel.sum())])[:, :3]
        d = tree.query(X)[0].min() * 1000
        best = d if best is None else min(best, d)
    if best is not None:
        print(f'{mesh.get("name", node.get("name"))}: nearest {best:.2f} mm')
