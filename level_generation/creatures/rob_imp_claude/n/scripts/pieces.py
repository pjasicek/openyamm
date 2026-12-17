"""Connected pieces of a skinned GLB's LOD0 mesh (shared vertex positions joined): size, bind centroid (Blender
coords, floor at 0), dominant joints. Args: <glb> [max verts to list]"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
m = Model(Glb(sys.argv[1]))
MX = int(sys.argv[2]) if len(sys.argv) > 2 else 400
nodes = m.glb.json['nodes']
for prim in m.primitives:
    P = prim['positions']; T = prim['triangles']
    _, key = np.unique(P.round(6), axis=0, return_inverse=True)
    key = key.ravel()
    par = np.arange(key.max() + 1)

    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]; x = par[x]
        return x
    for a, b, c in key[T]:
        ra, rb, rc = find(a), find(b), find(c)
        par[rb] = ra; par[find(rc)] = ra
    root = np.array([find(k) for k in key])
    u, inv, cnt = np.unique(root, return_inverse=True, return_counts=True)
    dom = prim['joints'][np.arange(len(P)), prim['weights'].argmax(1)]
    print('PIECES', len(u))
    for k in np.argsort(-cnt):
        if cnt[k] > MX:
            print('BIG', cnt[k]); continue
        sel = inv == k
        c = P[sel].mean(0)
        names, nc = np.unique([nodes[m.joints[j]].get('name') for j in dom[sel]], return_counts=True)
        print('PIECE %5d at (%.2f %.2f %.2f) %s' % (cnt[k], c[0], -c[2], c[1], dict(zip(names.tolist(), nc.tolist()))))
