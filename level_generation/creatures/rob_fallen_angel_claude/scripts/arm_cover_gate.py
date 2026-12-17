"""Forearm fix gate: do the parts hidden under each forearm tube at rest (upper arm end, hand base) stay hidden in
every clip? At rest each covered vertex of an inner part gets its cover point: where the ray from the forearm axis
through it meets the tube (triangle + barycentrics; outward = away from the axis). Per clip at 30 fps on LOD0, the
vertex's signed distance from its posed cover point along the posed cover triangle's outward normal; > 0 means it
pokes out through the tube there. Reports per clip and arm: the most poking vertices' reach (cm) and how many exceed
1 mm. Parts are found as in tube_flush.py.
Usage: arm_cover_gate.py <glb> [clip ...]"""
import re
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared'))
import extra_clip_gates as ecg  # noqa: E402
from glb import Glb  # noqa: E402
from forearm_probe import kind_of, side_of  # noqa: E402


def first_hit(o, dvec, V, T):
    p0, p1, p2 = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    e1, e2 = p1 - p0, p2 - p0
    h = np.cross(dvec, e2)
    det = (e1 * h).sum(1)
    good = np.abs(det) > 1e-14
    inv = np.where(good, 1.0 / np.where(good, det, 1.0), 0.0)
    s = o - p0
    u = (s * h).sum(1) * inv
    q = np.cross(s, e1)
    v = (q @ dvec) * inv
    t = (e2 * q).sum(1) * inv
    hit = good & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0)
    if not hit.any():
        return None
    k = np.nonzero(hit)[0][np.argmax(t[hit])]
    return k, u[k], v[k], t[k]


path = sys.argv[1]
ref_path = None
if '--ref' in sys.argv:          # cover points from another GLB of the same topology (the body before a change)
    k = sys.argv.index('--ref')
    ref_path = sys.argv[k + 1]
    del sys.argv[k:k + 2]
G = Glb(ref_path or path)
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
covers = {}
for side in ('R', 'L'):
    fa = sorted([n for n in jn if side_of(n) == side and kind_of(n) == 'forearm'], key=len)[0]
    hand = sorted([n for n in jn if side_of(n) == side and kind_of(n) == 'hand'], key=len)[0]
    e, w = bind[fa], bind[hand]
    L = np.linalg.norm(w - e)
    ax = (w - e) / L
    chain = [jn.index(n) for n in jn if side_of(n) == side and re.search(r'arm|hand|finger|thumb', n, re.I)]
    armw = (W * np.isin(J, chain)).sum(1)
    d = P - e
    al = d @ ax
    t = al / L
    rv = d - np.outer(al, ax)
    r = np.linalg.norm(rv, axis=1)
    near = (armw > 0.5) & (t > -0.2) & (t < 1.3) & (r < 0.10)
    tube, best = None, 0
    for c in np.unique(vcomp[near]):
        allc = vcomp == c
        here = allc & near
        if here.sum() / allc.sum() > 0.9 and t[here].min() < 0.15 and t[here].max() > 0.9 and here.sum() > best:
            tube, best = c, here.sum()
    TT = T[tcomp == tube]
    inner = np.nonzero(near & (vcomp != tube))[0]
    rec = []
    for v in inner:
        h = first_hit(e + al[v] * ax, rv[v] / max(r[v], 1e-9), P, TT)
        if h is not None and h[3] > r[v] - 1e-4:
            rec.append((v, TT[h[0]], h[1], h[2]))
    covers[side] = rec
    print(f'{side}: tube part {tube}, inner vertices near {len(inner)}, covered at rest {len(rec)}')
body = ecg.Body(path)
clips = ['rest'] + (sys.argv[2:] or [x['name'] for x in doc['animations']])
worst = 0.0
for clip in clips:
    ts = [0.0] if clip == 'rest' else ecg.frames(body.model, clip, 30)
    res = {s: [0.0, 0] for s in covers}
    for tm in ts:
        V = body.posed(None if clip == 'rest' else clip, tm)[0][:n0]
        for side, rec in covers.items():
            if not rec:
                continue
            vi = np.array([x[0] for x in rec])
            tri = np.array([x[1] for x in rec])
            u = np.array([x[2] for x in rec])
            w2 = np.array([x[3] for x in rec])
            p0, p1, p2 = V[tri[:, 0]], V[tri[:, 1]], V[tri[:, 2]]
            cp = p0 + (p1 - p0) * u[:, None] + (p2 - p0) * w2[:, None]
            nrm = np.cross(p1 - p0, p2 - p0)
            nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
            # outward: same side as the rest-pose ray direction, posed: from the tube centroid
            cen = V[np.unique(tri)].mean(0)
            flip = ((cp - cen) * nrm).sum(1) < 0
            nrm[flip] *= -1
            sd = ((V[vi] - cp) * nrm).sum(1)
            if '--debug' in sys.argv[2:] or (clip == 'rest' and sd.max() > 0.003):
                k = int(sd.argmax())
                dv = P[vi[k]] - P[tri[k, 0]]
                print(f'    {clip} {side} worst vertex {vi[k]} rest pos {np.round(P[vi[k]], 3)} reach '
                      f'{sd[k] * 100:.2f} cm; cover tri {tri[k]} rest dist to tri v0 {np.linalg.norm(dv) * 100:.2f}')
            res[side][0] = max(res[side][0], float(sd.max()))
            res[side][1] = max(res[side][1], int((sd > 0.001).sum()))
    worst = max(worst, max(v[0] for v in res.values()))
    print(f'{clip:9s} ' + ' | '.join(f'{s} reach {v[0] * 100:+.2f} cm, verts > 1 mm {v[1]}' for s, v in res.items()))
print('ARM COVER worst reach cm', round(worst * 100, 2))
