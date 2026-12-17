"""Saddle horn weighting candidates, offline on a check GLB: how deep the horn goes into the wolf body (signed distance
of horn vertices to the nearest body triangle, negative inside) and how far it moves against Bone35 (the rider's
parent, so the left hand must follow it), every clip at 10 fps.
Candidates: B35 (now: rigid on Bone35), B32 (rigid on Bone32), row (one weight row for the whole horn: the mean
weights of the body vertices under it), row_k (the same over the k nearest body vertices of the horn's base).
Usage: python3 horn_eval.py <glb> [--json out]"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
N = HERE.parent
sys.path.insert(0, str(N.parents[0] / 'claude_shared' / 'floor'))
sys.path.insert(0, str(HERE))
from glb_pose import Glb, Model  # noqa: E402
import rider_geom as G  # noqa: E402

GLB = sys.argv[1]
g = Glb(GLB)
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
SK = [p for p in m.primitives if p['skinned']][0]
X0, T = SK['positions'], SK['triangles']
JI, WT = SK['joints'], SK['weights']
JN = np.array([names[j] for j in m.joints])
jidx = {n: i for i, n in enumerate(JN)}
dom = JN[JI[np.arange(len(X0)), WT.argmax(1)]]
# components (welded)
_, weld = np.unique(np.round(X0, 5), axis=0, return_inverse=True)
weld = weld.ravel()
par = np.arange(weld.max() + 1)


def find(a):
    while par[a] != a:
        par[a] = par[par[a]]
        a = par[a]
    return a


for t in T:
    a = find(weld[t[0]])
    for i in t[1:]:
        b = find(weld[i])
        par[b] = a
root = np.array([find(weld[i]) for i in range(len(X0))])
rider = np.char.startswith(dom.astype(str), 'B_')
labs = np.unique(root)
body_lab = max(labs, key=lambda L: ((root == L) & ~rider).sum())
body = root == body_lab
# the horn: a component, all vertices rigid on Bone35, not rider, not body
cands = []
for L in labs:
    ids = np.nonzero(root == L)[0]
    if L == body_lab or rider[ids].any():
        continue
    if (dom[ids] == 'Bone35').all() and (WT[ids].max(1) > 0.999).all():
        cands.append(ids)
horn = max(cands, key=len)
body_t = T[body[T].all(1)]
# weight matrix in joint space
NJ = len(JN)
Wfull = np.zeros((len(X0), NJ))
np.add.at(Wfull, (np.repeat(np.arange(len(X0)), JI.shape[1]), JI.ravel()), WT.ravel())
bv = np.nonzero(body)[0]
kd = cKDTree(X0[bv])
d_under, j_under = kd.query(X0[horn], k=6)
row_all = Wfull[bv[np.unique(j_under)]].mean(0)
base = horn[X0[horn][:, 1] <= np.percentile(X0[horn][:, 1], 25)]      # glTF +Y up: the horn's lowest quarter
_, jb = kd.query(X0[base], k=8)
row_base = Wfull[bv[np.unique(jb)]].mean(0)


def onehot(n):
    r = np.zeros(NJ)
    r[jidx[n]] = 1
    return r


CAND = {'B35': onehot('Bone35'), 'row': row_all}
for a in (0.2, 0.35, 0.5):
    CAND[f'B35_26_{a}'] = (1 - a) * onehot('Bone35') + a * onehot('Bone26')
    CAND[f'B32_26_{a}'] = (1 - a) * onehot('Bone32') + a * onehot('Bone26')
REP = {'glb': GLB, 'horn_verts': int(len(horn)),
       'rows': {k: {JN[j]: round(float(v[j]), 3) for j in np.argsort(-v)[:5] if v[j] > 0.005} for k, v in CAND.items()},
       'clips': {}}
print('HORN', len(horn), json.dumps(REP['rows']))
inv = m.inverse_binds
_vt0 = np.unique(body_t)
_cl0 = _vt0[np.isfinite(cKDTree(X0[horn]).query(X0[_vt0], distance_upper_bound=0.4)[0])]
D_REF = G.point_tri_signed(X0[horn], X0, body_t[np.isin(body_t, _cl0).any(1)])
VIS = D_REF > 0.005     # horn vertices outside the body at bind: the visible horn
REP['visible_horn_verts'] = int(VIS.sum())
print('VISIBLE', int(VIS.sum()), 'of', len(horn))
for clip in m.clips:
    ts = m.clip_times(clip)
    res = {k: {'min_cm': 9e9, 'at': None, 'move_cm': 0.0} for k in CAND}
    for t in np.arange(ts[0], ts[-1] + 1e-6, 0.1):
        wm = m.world(m.sample(clip, t))
        pal = wm[m.joints] @ inv
        P = m.skinned_positions(wm)[0][0]
        H = np.c_[X0[horn], np.ones(len(horn))]
        near = np.isfinite(cKDTree(H[:, :3] @ np.eye(3)).query(X0[np.unique(body_t)], distance_upper_bound=10)[0])
        for k, row in CAND.items():
            M = np.einsum('j,jab->ab', row, pal)
            Q = H @ M.T
            Q = Q[:, :3]
            ref = (H @ pal[jidx['Bone35']].T)[:, :3]
            vt = np.unique(body_t)
            close = vt[np.isfinite(cKDTree(Q).query(P[vt], distance_upper_bound=0.4)[0])]
            tri = body_t[np.isin(body_t, close).any(1)]
            d = G.point_tri_signed(Q[VIS], P, tri) if len(tri) else np.array([9.0])
            if d.min() < res[k]['min_cm'] / 100:
                res[k]['min_cm'] = round(float(d.min()) * 100, 2)
                res[k]['at'] = round(float(t), 2)
            res[k]['move_cm'] = round(max(res[k]['move_cm'], float(np.linalg.norm(Q - ref, axis=1).max()) * 100), 2)
    REP['clips'][clip] = res
    print('CLIP', clip, json.dumps(res))
if '--json' in sys.argv:
    json.dump(REP, open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1)
