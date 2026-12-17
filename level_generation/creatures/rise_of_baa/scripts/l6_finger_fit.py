#!/usr/bin/env python3
"""Lane L6 (servant grip): finger joints and finger skin weights for a mitten-weighted hand, from the mesh by
connectivity (the gob2 route: fingers from the mesh, joints on the finger centrelines, weights by finger and
phalanx). For a body whose hand skin is 100 % on B_<s>_Hand and whose finger bones do not lie in the mesh fingers.

Bind space, LOD0 (the first skinned primitive). The hand skin is the small-triangle connected part of the
hand-weighted skin (split vertices welded; the sleeve flaps, a part of large triangles, keep their weights). Each
digit is given by its tip (--tips, bind-space points; the nearest hand-skin vertex). On the welded edge graph:
  * territory: a vertex belongs to the digit whose tip is geodesically nearest, if that distance s < the digit's
    length (--len-finger / --len-thumb cm);
  * joints: the distal joint at s = 27 %, the middle at 57 % and the proximal (knuckle) at 92 % of the length for the
    fingers, 33 % / 66 % / 96 % for the thumb; each joint's new bind position is the centroid of its digit's
    territory vertices with |s - s_joint| < 0.5 cm (the skin ring there; at least the 6 nearest in s); the joints keep their bind rotations;
  * weights: distal phalanx (s < s_dist) on <digit>2, middle on <digit>1, proximal on <digit>, beyond the knuckle on
    the hand, with linear blends of +-0.5 cm at the phalanx joints and +-1.0 cm at the knuckle. A vertex's hand-group
    weight (hand + fingers) is split this way; its other influences stay.
Writes <out json>: "joints" {name: {"translation": new local rest translation, "inverse_bind": 16 floats (column
major), "translation_before", "inverse_bind_before"}} and "weights" {"joints": [hand, finger joints...], "points":
LOD0 bind positions of every hand-group vertex (sleeve included), "fractions": per point the split over "joints"}.
rise_of_baa/scripts/l6_rig_fix_apply.py applies it to any build of the body (all meshes: LODs and shadows by the
nearest point).
Usage: l6_finger_fit.py <body glb> <side L|R> <out json> --tips "thumb:x,y,z;index:...;middle:...;ring:...;little:..."
       [--len-finger 7.0] [--len-thumb 6.0]"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components, dijkstra

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model, quaternion_matrix  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('glb')
ap.add_argument('side')
ap.add_argument('out')
ap.add_argument('--tips', required=True)
ap.add_argument('--len-finger', type=float, default=7.0)
ap.add_argument('--len-thumb', type=float, default=6.0)
a = ap.parse_args()
s = a.side
g = Glb(a.glb)
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
ni = {n: i for i, n in enumerate(names)}
jn = [names[j] for j in m.joints]
ibm = m.inverse_binds.astype(float)
bind = np.linalg.inv(ibm)
thumb_names = [f'B_{s}_Finger0'] + [n for n in (f'B_{s}_Finger01', f'B_{s}_Finger0.001') if n in ni][:1] + \
    [n for n in (f'B_{s}_Finger02', f'B_{s}_Finger0.002') if n in ni][:1]
chains = {'thumb': thumb_names}
for i, nm in zip((1, 2, 3, 4), ('index', 'middle', 'ring', 'little')):
    chains[nm] = [f'B_{s}_Finger{i}', f'B_{s}_Finger{i}1', f'B_{s}_Finger{i}2']
group = [f'B_{s}_Hand'] + [n for c in chains.values() for n in c]
gi = [jn.index(n) for n in group]

# rest world (the TRS chain) must equal the bind for the joints we move
Wr = m.world({})
for n in group:
    d = np.abs(Wr[ni[n]] - bind[jn.index(n)]).max()
    if d > 1e-4:
        raise SystemExit(f'{n}: rest world differs from its bind by {d:.2e}; the fit assumes bind = rest')

p = next(pr for pr in m.primitives if pr['skinned'])
X = p['positions']
J, Wt = p['joints'], p['weights']
wg = np.where(np.isin(J, gi), Wt, 0).sum(1)
_, inv = np.unique(np.round(X / 1e-4).astype(np.int64), axis=0, return_inverse=True)
inv = inv.ravel()
nU = inv.max() + 1
UX = np.zeros((nU, 3))
UX[inv] = X
tri = p['triangles'][(wg[p['triangles']] > 0).all(1)]
T = inv[tri]
area = 0.5 * np.linalg.norm(np.cross(UX[T[:, 1]] - UX[T[:, 0]], UX[T[:, 2]] - UX[T[:, 0]]), axis=1)
e = np.r_[T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]
_, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(nU, nU)), directed=False)
skin = min(set(lab[T[:, 0]]), key=lambda c: area[lab[T[:, 0]] == c].mean())
T = T[lab[T[:, 0]] == skin]
e = np.r_[T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]
G = coo_matrix((np.linalg.norm(UX[e[:, 0]] - UX[e[:, 1]], axis=1), (e[:, 0], e[:, 1])), shape=(nU, nU)).tocsr()
G = G.maximum(G.T)
vid = np.unique(T.ravel())
tips = {}
for item in a.tips.split(';'):
    k, v = item.split(':')
    q = np.array([float(x) for x in v.split(',')])
    tips[k] = vid[np.argmin(np.linalg.norm(UX[vid] - q, axis=1))]
D = {k: dijkstra(G, indices=t) for k, t in tips.items()}
digits = list(chains)
Dm = np.stack([D[k] for k in digits], 1)
own = np.argmin(Dm, 1)
smin = Dm.min(1)
length = {k: (a.len_thumb if k == 'thumb' else a.len_finger) / 100 for k in digits}
fr = {'thumb': (0.33, 0.66, 0.96)}
for k in digits[1:]:
    fr[k] = (0.27, 0.57, 0.92)

out = {'side': s, 'tips': {k: UX[t].tolist() for k, t in tips.items()}, 'joints': {}, 'report': {}}
newpos = {}
for di, k in enumerate(digits):
    terr = vid[(own[vid] == di) & (smin[vid] < length[k])]
    sj = [f * length[k] for f in fr[k]]           # distal, middle, proximal joint distances from the tip
    for jname, sv in zip(reversed(chains[k]), sj):   # chain order is proximal..distal
        ring = terr[np.abs(D[k][terr] - sv) < 0.005]
        if len(ring) < 6:                               # a low-poly ring: the 6 nearest in s
            ring = terr[np.argsort(np.abs(D[k][terr] - sv))[:6]]
        newpos[jname] = UX[ring].mean(0)
    out['report'][k] = {'territory_vertices': int(len(terr)), 'tip': UX[tips[k]].round(4).tolist(),
                        'joint_shift_cm': {n: round(float(np.linalg.norm(newpos[n] - bind[jn.index(n)][:3, 3]) * 100), 2)
                                           for n in chains[k]}}

# new binds: same rotation, new position; local rest translation from the new parent bind
newbind = {}
for n in group[1:]:
    B = bind[jn.index(n)].copy()
    B[:3, 3] = newpos[n]
    newbind[n] = B
for n in group[1:]:
    par = names[m.parent[ni[n]]]
    PB = newbind.get(par, bind[jn.index(par)] if par in jn else Wr[ni[par]])
    tl = (np.linalg.inv(PB) @ np.r_[newpos[n], 1.0])[:3]
    out['joints'][n] = {'translation': tl.tolist(), 'translation_before': m.rest[ni[n]][0].tolist(),
                        'inverse_bind': np.linalg.inv(newbind[n]).T.ravel().tolist(),
                        'inverse_bind_before': ibm[jn.index(n)].T.ravel().tolist()}
    # the rotation part of the local rest must not change: check
    R0 = quaternion_matrix(m.rest[ni[n]][1])[:3, :3]
    Rl = (np.linalg.inv(PB) @ newbind[n])[:3, :3]
    sc = np.linalg.norm(Rl, axis=0)
    if np.abs(Rl / sc - R0).max() > 1e-3:
        raise SystemExit(f'{n}: local rotation would change')

# weights: fractions over the group for every LOD0 hand-group vertex (unwelded indices -> welded s)
frac = np.zeros((len(X), len(group)))
frac[:, 0] = 1.0
col = {n: i for i, n in enumerate(group)}


def ramp(x, x0, half):
    """0 below x0 - half, 1 above x0 + half."""
    return np.clip((x - (x0 - half)) / (2 * half), 0, 1)


inskin = np.zeros(nU, bool)
inskin[vid] = True
counts = {}
for k, ch in chains.items():
    di = digits.index(k)
    sj = [f * length[k] for f in fr[k]]
    for v in np.flatnonzero(wg > 0):
        u = inv[v]
        if not inskin[u] or own[u] != di:
            continue
        sv = D[k][u]
        if sv > sj[2] + 0.01:
            continue
        hand = ramp(sv, sj[2], 0.01)                 # beyond the knuckle: hand
        prox = ramp(sv, sj[1], 0.005) - hand         # proximal phalanx
        mid = ramp(sv, sj[0], 0.005) - ramp(sv, sj[1], 0.005)
        dist = 1 - ramp(sv, sj[0], 0.005)
        f = np.zeros(len(group))
        f[0] = hand
        f[col[ch[0]]] = prox
        f[col[ch[1]]] = mid
        f[col[ch[2]]] = dist
        frac[v] = f / f.sum()
        counts[k] = counts.get(k, 0) + 1
sel = np.flatnonzero(wg > 0)
out['weights'] = {'joints': group, 'points': X[sel].round(6).tolist(), 'fractions': frac[sel].round(5).tolist()}
out['report']['finger_vertices'] = counts
Path(a.out).write_text(json.dumps(out) + '\n')
print(json.dumps(out['report'], indent=1))
print('WROTE', a.out, 'table points', len(sel))
