"""Saddle horn fix candidates, offline on a check GLB: the horn rigid on a weight row h, and the wolf skin round the
horn pulled toward the same row (stiffened withers): body vertex weights w' = (1 - s) w + s h, s = 1 within r0 of the
visible horn falling smoothly to 0 at r. Reports per clip (10 fps): the deepest visible horn vertex (signed distance
to the posed, re-weighted body, cm; bind is +0.5), how far the horn moves against Bone35 (cm; the left hand follows)
and how far the re-weighted skin moves from the current skin (cm).
Usage: python3 horn_fit.py <glb> [--json out]"""
import json
import os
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
        par[find(weld[i])] = a
root = np.array([find(weld[i]) for i in range(len(X0))])
rider = np.char.startswith(dom.astype(str), 'B_')
labs = np.unique(root)
body_lab = max(labs, key=lambda L: ((root == L) & ~rider).sum())
body = root == body_lab
horn = max([np.nonzero(root == L)[0] for L in labs if L != body_lab and not rider[root == L].any()
            and (dom[root == L] == 'Bone35').all() and (WT[root == L].max(1) > 0.999).all()], key=len)
body_t = T[body[T].all(1)]
NJ = len(JN)
Wfull = np.zeros((len(X0), NJ))
np.add.at(Wfull, (np.repeat(np.arange(len(X0)), JI.shape[1]), JI.ravel()), WT.ravel())
bv = np.nonzero(body)[0]
vt0 = np.unique(body_t)
cl0 = vt0[np.isfinite(cKDTree(X0[horn]).query(X0[vt0], distance_upper_bound=0.4)[0])]
D_REF = G.point_tri_signed(X0[horn], X0, body_t[np.isin(body_t, cl0).any(1)])
VIS = horn[D_REF > 0.005]
dist_h = cKDTree(X0[VIS]).query(X0[bv])[0]
REGION = bv[dist_h < 0.6]          # body vertices that matter here
reg_t = body_t[np.isin(body_t, REGION).all(1)]


def onehot(n):
    r = np.zeros(NJ)
    r[jidx[n]] = 1
    return r


ROWS = {'B35': onehot('Bone35'), 'B35_26_0.2': 0.8 * onehot('Bone35') + 0.2 * onehot('Bone26')}
STIFF = [(0, 0), (0.06, 0.15), (0.1, 0.25)]
REP = {'glb': GLB, 'horn': int(len(horn)), 'visible': int(len(VIS)), 'cands': {}}
inv = m.inverse_binds
H = np.c_[X0, np.ones(len(X0))]
frames = []
for clip in m.clips:
    ts = m.clip_times(clip)
    for t in np.arange(ts[0], ts[-1] + 1e-6, 0.1):
        frames.append((clip, float(t), m.world(m.sample(clip, t))[m.joints] @ inv))
for hn, h in ({} if os.environ.get('HORN_SHIFT') == '1' or os.environ.get('HORN_WIND') == '1' else ROWS).items():
    for r0, r1 in STIFF:
        key = f'{hn}|stiff{r0}-{r1}'
        W = Wfull.copy()
        if r1 > 0:
            s = np.clip((r1 - dist_h) / (r1 - r0), 0, 1)
            s = s * s * (3 - 2 * s)
            W[bv] = (1 - s[:, None]) * W[bv] + s[:, None] * h[None]
        W[horn] = h
        res = {}
        for clip, t, pal in frames:
            ids = np.concatenate([REGION, horn])
            Mv = np.einsum('vj,jab->vab', W[ids], pal)
            Q = np.einsum('vab,vb->va', Mv, H[ids])[:, :3]
            M0 = np.einsum('vj,jab->vab', Wfull[REGION], pal)
            Q0 = np.einsum('vab,vb->va', M0, H[REGION])[:, :3]
            P = np.zeros((len(X0), 3))
            P[ids] = Q
            vis = P[VIS]
            d = G.point_tri_signed(vis, P, reg_t)
            ref = (H[horn] @ pal[jidx['Bone35']].T)[:, :3]
            mv = float(np.linalg.norm(P[horn] - ref, axis=1).max())
            sk = float(np.linalg.norm(P[REGION] - Q0, axis=1).max())
            rr = res.setdefault(clip, {'sink_cm': 9e9, 'at': None, 'move_cm': 0, 'skin_cm': 0})
            if d.min() * 100 < rr['sink_cm']:
                rr['sink_cm'] = round(float(d.min()) * 100, 2)
                rr['at'] = round(t, 2)
            rr['move_cm'] = round(max(rr['move_cm'], mv * 100), 2)
            rr['skin_cm'] = round(max(rr['skin_cm'], sk * 100), 2)
        REP['cands'][key] = res
        print('CAND', key.ljust(28), ' '.join(f'{c}:{v["sink_cm"]}/{v["move_cm"]}/{v["skin_cm"]}' for c, v in res.items()))
import os  # noqa: E402
if os.environ.get('HORN_WIND') == '1':
    # winding numbers against the whole closed wolf body: visible horn vertices inside it, and how deep
    cands = {'B35': onehot('Bone35'), 'B35_26_0.2': 0.8 * onehot('Bone35') + 0.2 * onehot('Bone26'),
             'B35_26_0.35': 0.65 * onehot('Bone35') + 0.35 * onehot('Bone26'), 'B32': onehot('Bone32'),
             'B35_32_0.5': 0.5 * onehot('Bone35') + 0.5 * onehot('Bone32')}
    for k, h in cands.items():
        res = {}
        for clip, t, pal in frames:
            P = np.einsum('vab,vb->va', np.einsum('vj,jab->vab', Wfull[bv], pal), H[bv])[:, :3]
            PP = np.zeros((len(X0), 3))
            PP[bv] = P
            V = (H[VIS] @ np.einsum('j,jab->ab', h, pal).T)[:, :3]
            wn = G.winding(V, PP, body_t)
            inside = wn > 0.5
            depth = float(G.point_tri_distance(V[inside], PP, reg_t).max()) if inside.any() else 0.0
            r = res.setdefault(clip, {'n_in': 0, 'depth_cm': 0.0, 'at': None})
            if depth * 100 > r['depth_cm']:
                r['depth_cm'], r['at'] = round(depth * 100, 2), round(t, 2)
            r['n_in'] = max(r['n_in'], int(inside.sum()))
        print('WIND', k.ljust(12), ' '.join(f'{c}:{v["n_in"]}/{v["depth_cm"]}@{v["at"]}' for c, v in res.items()))
if os.environ.get('HORN_SHIFT') == '1':
    h = onehot('Bone35')
    for dy in (0.0, 0.05, 0.1, 0.15, 0.2):
        for dz in (0.0, 0.03):
            X = X0.copy()
            X[horn] += np.array([0.0, dz, -dy])          # glTF: +Y up, -Z = blender +Y (toward the tail)
            Hs = np.c_[X, np.ones(len(X))]
            d_ref = G.point_tri_signed(X[horn], X0, body_t[np.isin(body_t, cl0).any(1)])
            vis = horn[d_ref > 0.005]
            res = {'bind_min_cm': round(float(d_ref.min()) * 100, 2), 'bind_vis': int(len(vis))}
            for clip, t, pal in frames:
                M0 = np.einsum('vj,jab->vab', Wfull[REGION], pal)
                P = np.zeros((len(X0), 3))
                P[REGION] = np.einsum('vab,vb->va', M0, H[REGION])[:, :3]
                V = (Hs[vis] @ pal[jidx['Bone35']].T)[:, :3]
                d = G.point_tri_signed(V, P, reg_t)
                k = clip
                if d.min() * 100 < res.get(k, 9e9):
                    res[k] = round(float(d.min()) * 100, 2)
            print('SHIFT', dy, dz, json.dumps(res))
if '--json' in sys.argv:
    json.dump(REP, open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1)
