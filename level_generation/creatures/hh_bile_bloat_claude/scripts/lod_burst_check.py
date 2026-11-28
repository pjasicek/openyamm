#!/usr/bin/env python3
"""Burst check per LOD mesh (also the shadow meshes): pose every mesh of the GLB (not only LOD0) with the Death/Dead
clips and report the longest edge against rest. A decimated LOD that welded a shard to the husk shows up as a long
edge (a sheet stretched between the flying shard and the husk).   lod_burst_check.py <glb>"""
import sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(P.parent / 'claude_shared' / 'floor'))
import glb_pose
g = glb_pose.Glb(Path(sys.argv[1]))
m = glb_pose.Model(g)
d = g.json
skin_node = next(i for i, n in enumerate(d['nodes']) if 'skin' in n)
for mi, mesh in enumerate(d['meshes']):
    prim = mesh['primitives'][0]
    pos = g.accessor(prim['attributes']['POSITION']).astype(float)
    tri = g.accessor(prim['indices']).astype(np.int64).reshape(-1, 3)
    J = g.accessor(prim['attributes']['JOINTS_0']).astype(np.int64)
    W = g.accessor(prim['attributes']['WEIGHTS_0']).astype(float)
    W /= np.maximum(W.sum(1, keepdims=True), 1e-12)
    e = np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]])
    l0 = np.linalg.norm(pos[e[:, 0]] - pos[e[:, 1]], axis=1)
    res = []
    for clip, t in (('Death', 0.45), ('Death', 0.75), ('Dead', 0.5)):
        world = m.world(m.sample(clip, t))
        pal = world[m.joints] @ m.inverse_binds
        h = np.c_[pos, np.ones(len(pos))]
        p = np.einsum('vij,vj->vi', np.einsum('vk,vkij->vij', W, pal[J]), h)[:, :3]
        l1 = np.linalg.norm(p[e[:, 0]] - p[e[:, 1]], axis=1)
        res.append(f'{clip}@{t}: max edge {l1.max():.2f} m (rest max {l0.max():.2f}), edges >0.5 m: {int((l1 > 0.5).sum())}')
    print(mesh['name'], len(tri), '|', ' ; '.join(res))
