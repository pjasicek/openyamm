#!/usr/bin/env python3
"""Where a mpqem candidate's error sits, without Blender: every source vertex the candidate dropped, posed at 10 Hz in every
clip, distance to the posed candidate surface (16 nearest candidate faces by centroid, exact closest point). Kept vertices
are on the candidate, so this is the source->candidate half of reduce_ladder.py's two-way error.
Usage: err_np.py <glb> <node> <mp.npz> <glb_sets.npz> [hz]  -> per group: dropped vertices, p90/p99/max mm, worst clip:time, where"""
import sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / 'scripts')); sys.path.insert(0, str(HERE.parent / 'claude_shared' / 'floor'))
sys.path.insert(0, str(HERE.parent / 'claude_shared'))
import bglbio as gb  # noqa: E402
from glb_pose import Glb, Model  # noqa: E402
from detached_parts_audit import closest_on_triangles  # noqa: E402
glb, node, mpz, setz = sys.argv[1:5]; HZ = float(sys.argv[5]) if len(sys.argv) > 5 else 10
doc, b = gb.read(glb)
ni = next(i for i, n in enumerate(doc['nodes']) if n.get('name') == node and 'mesh' in n)
prims = gb.prims(doc, b, doc['nodes'][ni]['mesh'])
model = Model(Glb(glb)); mine = [k for k, e in enumerate(model.primitives) if e['node'] == ni]
mp = np.load(mpz); sets = np.load(setz); group = sets['group']; off = np.cumsum([0] + [len(p['T']) for p in prims])
# vertex group = group of any face using it (first), per primitive
drops, cands, vgroups = [], [], []
for pi, pr in enumerate(prims):
    T = pr['T']; C = mp[pr['material']]
    P = pr['POSITION'].astype(np.float64)
    _, topo = np.unique(np.round(P, 6), axis=0, return_inverse=True); topo = topo.reshape(-1)
    used_topo = np.zeros(topo.max() + 1, bool); used_topo[topo[C.ravel()]] = True
    srcv = np.unique(T.ravel()); d = srcv[~used_topo[topo[srcv]]]
    g = np.zeros(len(P), np.int64); g[T.ravel()] = np.repeat(group[off[pi]:off[pi + 1]], 3)
    drops.append(d); cands.append(C); vgroups.append(g[d])
vmax = {}
res = {}; K = int(__import__("os").environ.get("ERR_K", "64"))
for clip in model.clips:
    t1 = model.clip_times(clip)[-1]
    for t in np.append(np.arange(0, t1, 1 / HZ), t1):
        sp = model.skinned_positions(model.world(model.sample(clip, t)))
        X = np.concatenate([sp[k][0] for k in mine]); vo = np.cumsum([0] + [len(sp[k][0]) for k in mine])
        C = np.concatenate([c + vo[i] for i, c in enumerate(cands)])
        D = np.concatenate([d + vo[i] for i, d in enumerate(drops)]); G = np.concatenate(vgroups)
        if not len(D):
            continue
        cen = X[C].mean(1); _, nn = cKDTree(cen).query(X[D], K)
        p = np.repeat(X[D], K, 0); tri = C[nn.ravel()]
        q, _ = closest_on_triangles(p, X[tri[:, 0]], X[tri[:, 1]], X[tri[:, 2]])
        dist = np.linalg.norm(p - q, axis=1).reshape(-1, K).min(1)
        DD = np.concatenate(drops)
        for v_, e_ in zip(DD, dist):
            if e_ > vmax.get(int(v_), (0, ''))[0]:
                vmax[int(v_)] = (float(e_), f'{clip}:{t:.2f}')
        for gl in np.unique(G):
            m = G == gl; r = res.setdefault(int(gl), {'all': [], 'worst': (0, '', None)})
            r['all'].append(dist[m]); k = int(np.argmax(dist[m]))
            if dist[m][k] > r['worst'][0]:
                r['worst'] = (float(dist[m][k]), f'{clip}:{t:.2f}', X[D[m][k]].round(3))
for gl, r in sorted(res.items()):
    a = np.concatenate(r['all']) * 1000
    print(f'group {gl}: dropped {int((np.concatenate(vgroups) == gl).sum())}, p90 {np.percentile(a, 90):.2f} p99 {np.percentile(a, 99):.2f} '
          f'max {a.max():.2f} mm at {r["worst"][1]} {r["worst"][2]}')
import os
if os.environ.get('ERR_DUMP'):
    import json
    json.dump({str(k): v for k, v in vmax.items()}, open(os.environ['ERR_DUMP'], 'w'))
    print('dumped', len(vmax), 'vertex maxima (first primitive indices)')
