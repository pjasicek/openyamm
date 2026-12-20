"""Lock the source faces around drifted faces (texture_drift.py > THRESH on faces over 3 cm2; smaller ones are invisible) so the next ladder keeps them exactly.
Usage: drift_lock.py <base keep .npy> <out .npy> <tag> ...  (radius REA_LOCK_R metres, default 0.03)"""
import os, sys, json
from pathlib import Path
work=Path(__file__).resolve().parents[2]/'work/s5'
import numpy as np
from scipy.spatial import cKDTree
base, out, tags = sys.argv[1], sys.argv[2], sys.argv[3:]
R = float(os.environ.get('REA_LOCK_R', '0.03')); THRESH = 40
src = np.load(work/'mesh_in.npz'); scen = src['verts'][src['faces']].mean(1)
keep = np.load(base).copy(); tree = cKDTree(scen); n0 = int(keep.sum())
for t in tags:
    d = np.load(work/f'mesh_{t}.npz'); drift = np.load(work/f'drift_{t}.npy')
    tri = d['verts'][d['faces']]
    area = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1) / 2
    bad=(drift > THRESH) & (area > 3e-4)
    audit=json.loads((work/f'uv_probe_{t}.json').read_text())
    for prim in audit['nodes']['M406'][0]:
        rows=np.flatnonzero(src['head'][d['sel']]==prim['primitive'])
        for item in prim['faces_list']:bad[rows[item['face']]]=True
    for i in np.flatnonzero(bad):
        for p in [*tri[i], tri[i].mean(0)]:
            keep[tree.query_ball_point(p, R)] = True
# An edit to the lining always has its mate on the outer panel.
lining=np.load(work/'sets.npz')['lining']
f=src['faces']
outside=np.flatnonzero((lining[f]>=0).all(1))
index={tuple(sorted(t)):i for i,t in enumerate(f)}
inside=np.array([index[tuple(sorted(t))] for t in lining[f[outside]]])
keep[inside]|=keep[outside]
keep[outside]=keep[inside]
np.save(out, keep); print('LOCK', n0, '->', int(keep.sum()), 'faces kept')
