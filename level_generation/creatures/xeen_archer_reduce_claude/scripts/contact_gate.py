#!/usr/bin/env python3
"""Contact gate, installed against reduced (the archer's G6 idea on the runtime data): per clip at 15 Hz, every point of
the bow, the arrow and the hands (hand, finger and forearm-twist dominant vertices of the installed body) gets its
signed distance to the rest of the body (torso shell, capelet, jerkin, legs, quiver; closest posed face, negative =
behind it) once on the installed faces and once on the reduced faces (an mpqem.py step: the same vertices). The
nearest-face sign is fooled by open hems and capes on its own (the installed body reads 8 cm "inside" in Standing at
the open jerkin hem, a false positive the archer README describes), so only the change counts: points that were clear
(>= 0) on the installed body and lie more than 5 mm behind the reduced one, both within 2 cm of the body (farther
signs are noise), and the largest decrease of the unsigned clearance of points within 2 cm.
Usage: contact_gate.py <installed glb> <mp npz> [out.json]"""
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / 'claude_shared' / 'floor'))
sys.path.insert(0, str(HERE / 'scripts'))
from glb_pose import Glb, Model  # noqa: E402
import bglbio as gb  # noqa: E402
from evaluate import closest  # noqa: E402

body = Path(sys.argv[1]); adir = body.parent
T1 = np.load(sys.argv[2])['p0'].astype(np.int64)
doc, b = gb.read(body); node = next(n for n in doc['nodes'] if n.get('name') == 'Archer' and 'mesh' in n)
pr = gb.prims(doc, b, node['mesh'])[0]
names = [doc['nodes'][j]['name'] for j in doc['skins'][0]['joints']]
J = pr['JOINTS_0']; W = pr['WEIGHTS_0'].astype(float); T = pr['T']
dom = np.array([names[j] for j in J[np.arange(len(J)), W.argmax(1)]])
handv = np.array([('Hand' in n or 'Finger' in n or 'ForearmTwist' in n) for n in dom])
skip = handv | np.isin(dom, ['Bow', 'StringNock', 'B_L_Forearm', 'B_R_Forearm'])
TB = [T[~skip[T].any(1)], T1[~skip[T1].any(1)]]            # targets: body faces without hand, forearm, string corners
model = Model(Glb(str(body)))
atts = {}
for stem, joint in (('xeen_archer_bow', 'Bow'), ('xeen_archer_arrow', 'Arrow')):
    d2, b2 = gb.read(adir / f'{stem}.glb'); nd = next(x for x in d2['nodes'] if 'mesh' in x)
    atts[joint] = (gb.prims(d2, b2, nd['mesh'])[0]['POSITION'].astype(float),
                   next(i for i, x in enumerate(doc['nodes']) if x.get('name') == joint))
VF = []
for Tb in TB:
    vf = [[] for _ in range(len(pr['POSITION']))]
    for f, t in enumerate(Tb):
        for v in t:
            vf[v].append(f)
    VF.append((vf, np.unique(Tb)))


def depth(q, X, k):
    Tb = TB[k]; vf, used = VF[k]
    _, nn = cKDTree(X[used]).query(q, 6)
    qi, fi = [], []
    for i, row in enumerate(used[nn]):
        s = {f for v in row for f in vf[v]}
        qi.append(np.full(len(s), i)); fi.append(np.fromiter(s, np.int64, len(s)))
    qi = np.concatenate(qi); fi = np.concatenate(fi)
    a, b_, c = (X[Tb[fi, k]] for k in range(3))
    cp = closest(q[qi], a, b_, c); n = np.cross(b_ - a, c - a); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    dd = np.linalg.norm(q[qi] - cp, axis=1); sd = np.sign(((q[qi] - cp) * n).sum(1)) * dd
    best = np.full(len(q), np.inf); arg = np.zeros(len(q), np.int64)
    order = np.argsort(dd)[::-1]
    best[qi[order]] = dd[order]; sgn = np.ones(len(q)); sgn[qi[order]] = np.sign(sd[order])
    return best * sgn


NEAR = 0.02
res = {}
for clip in model.clips:
    t1 = model.clip_times(clip)[-1]; rows = {k: [0, 0.0] for k in ('bow', 'arrow', 'hands')}
    for t in np.append(np.arange(0, t1, 1 / 15), t1):
        world = model.world(model.sample(clip, t))
        X = model.skinned_positions(world)[0][0]
        qs = {'hands': X[np.flatnonzero(handv)]}
        for k, (V, ni) in atts.items():
            M = world[ni]
            if abs(np.linalg.det(M[:3, :3])) > 1e-6:
                qs[k.lower()] = V @ M[:3, :3].T + M[:3, 3]
        for k, q in qs.items():
            d0, d1 = depth(q, X, 0), depth(q, X, 1)
            near = (np.abs(d0) < NEAR) & (np.abs(d1) < NEAR)
            rows[k][0] += int((near & (d0 >= 0) & (d1 < -0.005)).sum())
            rows[k][1] = max(rows[k][1], float(np.max(np.where(np.abs(d0) < NEAR, np.abs(d0) - np.abs(d1), 0))))
    res[clip] = {k: {'new_inside_points': v[0], 'max_clearance_loss_cm': round(v[1] * 100, 2)} for k, v in rows.items()}
    print(clip, res[clip], flush=True)
if len(sys.argv) > 3:
    Path(sys.argv[3]).write_text(json.dumps(res, indent=1))
