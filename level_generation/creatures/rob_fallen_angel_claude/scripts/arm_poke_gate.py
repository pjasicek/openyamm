"""Forearm fix gate: per clip at 30 fps on LOD0, triangles of the parts under each forearm tube (upper arm end, hand)
that cross the tube's triangles, and how far they reach outside it (cm, along the tube face normal). Base geometry has
some by design; the deflated forearm must add none that show. Parts are found as in tube_flush.py.
Usage: arm_poke_gate.py <glb> [clip ...]"""
import re
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared'))
import extra_clip_gates as ecg  # noqa: E402
from glb import Glb  # noqa: E402
from forearm_probe import kind_of, side_of  # noqa: E402

path = sys.argv[1]
G = Glb(path)
doc = G.doc
names = [n.get('name', '') for n in doc['nodes']]
skin = doc['skins'][0]
jn = [names[j] for j in skin['joints']]
ibm = G.accessor(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
bind = {jn[k]: np.linalg.inv(ibm[k])[:3, 3] for k in range(len(jn))}
node = next(n for n in doc['nodes'] if 'mesh' in n and 'skin' in n)
prim = doc['meshes'][node['mesh']]['primitives'][0]
P = G.accessor(prim['attributes']['POSITION']).astype(np.float64)
J = G.accessor(prim['attributes']['JOINTS_0'])
W = G.accessor(prim['attributes']['WEIGHTS_0'])
T = G.accessor(prim['indices']).reshape(-1, 3)
n0 = len(P)
key = np.round(P / 1e-4).astype(np.int64)
_, weld = np.unique(key, axis=0, return_inverse=True)
weld = weld.ravel()
TW = weld[T]
nv = weld.max() + 1
rows = np.concatenate([TW[:, 0], TW[:, 1], TW[:, 2]])
cols = np.concatenate([TW[:, 1], TW[:, 2], TW[:, 0]])
_, comp = connected_components(coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(nv, nv)), directed=False)
vcomp = comp[weld]
tcomp = vcomp[T[:, 0]]
pairs = {}
for side in ('R', 'L'):
    fa = sorted([n for n in jn if side_of(n) == side and kind_of(n) == 'forearm'], key=len)[0]
    hand = sorted([n for n in jn if side_of(n) == side and kind_of(n) == 'hand'], key=len)[0]
    e, w = bind[fa], bind[hand]
    L = np.linalg.norm(w - e)
    ax = (w - e) / L
    chain = [jn.index(n) for n in jn if side_of(n) == side and re.search(r'arm|hand|finger|thumb', n, re.I)]
    armw = (W * np.isin(J, chain)).sum(1)
    d = P - e
    t = d @ ax / L
    r = np.linalg.norm(d - np.outer(d @ ax, ax), axis=1)
    near = (armw > 0.5) & (t > -0.2) & (t < 1.3) & (r < 0.10)
    tube, best = None, 0
    for c in np.unique(vcomp[near]):
        allc = vcomp == c
        here = allc & near
        if here.sum() / allc.sum() > 0.9 and t[here].min() < 0.15 and t[here].max() > 0.9 and here.sum() > best:
            tube, best = c, here.sum()
    tt = np.nonzero(tcomp == tube)[0]
    cen = P[T].mean(1)
    dc = cen - e
    ct = dc @ ax / L
    cr = np.linalg.norm(dc - np.outer(dc @ ax, ax), axis=1)
    it = np.nonzero((tcomp != tube) & np.isin(tcomp, np.unique(vcomp[near])) & (ct > -0.3) & (ct < 1.4)
                    & (cr < 0.12))[0]
    pairs[side] = (tt, it)
body = ecg.Body(path)
assert len(body.model.primitives[0]['positions']) == n0
clips = sys.argv[2:] or [x['name'] for x in doc['animations']]
worst_all = 0.0
for clip in clips:
    ts = ecg.frames(body.model, clip, 30)
    out = []
    for side, (tt, it) in pairs.items():
        frames_hit, depth = 0, 0.0
        for tm in ts:
            V = body.posed(clip, tm)[0][:n0]
            A, B = T[tt], T[it]
            ca, cb = V[A].mean(1), V[B].mean(1)
            ra = np.linalg.norm(V[A] - ca[:, None], axis=2).max(1)
            rb = np.linalg.norm(V[B] - cb[:, None], axis=2).max(1)
            lists = cKDTree(cb).query_ball_point(ca, float(ra.max() + rb.max()))
            i = np.repeat(np.arange(len(A)), [len(x) for x in lists])
            if not len(i):
                continue
            j = np.concatenate([np.array(x, int) for x in lists])
            ok = np.linalg.norm(ca[i] - cb[j], axis=1) <= ra[i] + rb[j]
            i, j = i[ok], j[ok]
            h = ecg.seg_tri(V, A[i], B[j]) | ecg.seg_tri(V, B[j], A[i])
            if h.any():
                frames_hit += 1
                p0, p1, p2 = V[A[i[h], 0]], V[A[i[h], 1]], V[A[i[h], 2]]
                nrm = np.cross(p1 - p0, p2 - p0)
                nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
                reach = ((V[B[j[h]]] - p0[:, None]) * nrm[:, None]).sum(2).max(1)
                depth = max(depth, float(reach.max()))
        worst_all = max(worst_all, depth)
        out.append(f'{side} frames {frames_hit}/{len(ts)} reach {depth * 100:.2f} cm')
    print(f'{clip:9s} ' + ' | '.join(out))
print('ARM POKE worst reach cm', round(worst_all * 100, 2))
