#!/usr/bin/env python3
"""Tail floor clearance (gltf venv): in every clip where a tail vertex (LOD0, heaviest joint a tail bone) dips under
MARGIN, the tail chain is bent up on dense keys (48 fps): at each frame, the lowest offending vertex is raised by
turning the tail bone above it (half) and that bone's tail parent (half) about the world axis that lifts it, until
none dips; the per-bone corrections are spread in time (max over +-3 frames, then a Gaussian, sigma 2 frames) so the
lift eases in and out, then the solve repeats once on the smoothed result. Clips with no dip get the same dense keys unchanged (the floor pass after the LODs raises the body on every
key time, so dense keys keep the feet off the floor between the clip's own keys).
Death and Dead may lie on the floor (MARGIN_DEATH). Args: <in glb> <out glb>"""
import json, sys
from pathlib import Path
import numpy as np
from scipy import ndimage
from scipy.spatial.transform import Rotation as Rot
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
from pygltflib import GLTF2, Accessor, BufferView, AnimationSampler
IN, OUT = sys.argv[1:3]
MARGIN, MARGIN_DEATH, FPS = 0.015, 0.006, 48
m = Model(Glb(IN)); doc = m.glb.json; names = [n.get('name') for n in doc['nodes']]
CHAIN = ['Xtailbase', 'Xtailpiv', 'XtailA', 'XtailB', 'XtailC', 'XtailD', 'XtailE']
cid = [names.index(c) for c in CHAIN]
SK = [i for i, p in enumerate(m.primitives) if p['skinned']]
J = np.concatenate([m.primitives[i]['joints'] for i in SK]); Wt = np.concatenate([m.primitives[i]['weights'] for i in SK])
domn = np.array([m.joints[j] for j in J[np.arange(len(J)), np.argmax(Wt, 1)]])
istail = np.isin(domn, cid)
tv = np.nonzero(istail)[0]


def tail_points(local):
    W = m.world(local)
    P = m.skinned_positions(W)
    return W, np.concatenate([P[i][0] for i in SK])[tv]


def solve(clip, t, local, margin):
    moved = False
    for _ in range(40):
        W, pts = tail_points(local)
        k = int(np.argmin(pts[:, 1])); y = pts[k, 1]
        if y >= margin:
            break
        b = domn[tv[k]]; ib = cid.index(b)
        pivots = [c for c in (cid[max(ib - 1, 2)], cid[max(ib - 2, 2)])]
        for share, p in zip((0.5, 0.5), pivots):
            W = m.world(local)
            r = pts[k] - W[p][:3, 3]
            ax = np.cross(r, [0, 1, 0]); n = np.linalg.norm(ax)
            if n < 1e-6:
                continue
            ang = min(0.25, 1.15 * (margin - y) / max(np.linalg.norm(r[[0, 2]]), 0.06)) * share
            Rw = Rot.from_rotvec(ax / n * ang).as_matrix()
            Pp = W[m.parent[p]][:3, :3]; Pp = Pp / np.linalg.norm(Pp, axis=0)
            tr = local.setdefault(p, [x.copy() for x in m.rest[p]])
            lr = Rot.from_quat(tr[1]).as_matrix()
            tr[1] = Rot.from_matrix(Pp.T @ Rw @ Pp @ lr).as_quat()
        moved = True
    return local, moved


out = {}; rep = {}
for clip in m.clips:
    margin = MARGIN_DEATH if clip in ('Death', 'Dead') else MARGIN
    T = max(m.clip_times(clip)); ts = np.unique(np.concatenate([np.arange(0, T, 1 / FPS), [T]]))
    base = [m.sample(clip, t) for t in ts]
    orig = np.array([[base[f].get(c, m.rest[c])[1] for c in cid] for f in range(len(ts))])
    lows = [tail_points(l)[1][:, 1].min() for l in base]
    if min(lows) >= margin:                              # dense keys anyway: the later floor pass samples them
        out[clip] = (ts, orig); continue
    Q = orig.copy()
    for rnd in range(3):
        for f, t in enumerate(ts):
            local = {k: [x.copy() for x in v] for k, v in base[f].items()}
            for i, c in enumerate(cid):
                local.setdefault(c, [x.copy() for x in m.rest[c]])[1] = Q[f, i].copy()
            local, _ = solve(clip, t, local, margin)
            Q[f] = [local[c][1] for c in cid]
        # corrections as rotation vectors relative to the clip's own keys; spread them in time
        D = np.array([[(Rot.from_quat(Q[f, i]) * Rot.from_quat(orig[f, i]).inv()).as_rotvec() for i in range(len(cid))]
                      for f in range(len(ts))])
        mag = np.linalg.norm(D, axis=2)
        Dm = D.copy()
        for f in range(len(ts)):
            for i in range(len(cid)):
                win = range(max(0, f - 3), min(len(ts), f + 4))
                g = max(win, key=lambda h: mag[h, i]); Dm[f, i] = D[g, i]
        Ds = ndimage.gaussian_filter1d(Dm, 2.0, axis=0, mode='nearest')
        Q = np.array([[(Rot.from_rotvec(Ds[f, i]) * Rot.from_quat(orig[f, i])).as_quat() for i in range(len(cid))]
                      for f in range(len(ts))])
        lows2 = []
        for f in range(len(ts)):
            local = {k: [x.copy() for x in v] for k, v in base[f].items()}
            for i, c in enumerate(cid):
                local.setdefault(c, [x.copy() for x in m.rest[c]])[1] = Q[f, i]
            lows2.append(tail_points(local)[1][:, 1].min())
        if min(lows2) >= margin - 0.004:
            break
    for f in range(1, len(ts)):                          # quaternion hemisphere continuity
        for i in range(len(cid)):
            if np.dot(Q[f, i], Q[f - 1, i]) < 0:
                Q[f, i] = -Q[f, i]
    out[clip] = (ts, Q)
    rep[clip] = {'before': round(float(min(lows)), 3), 'after': round(float(min(lows2)), 3), 'rounds': rnd + 1,
                 'max_deg': round(float(np.degrees(np.linalg.norm(Ds, axis=2).max())), 1)}

g = GLTF2().load(IN); blob = bytearray(g.binary_blob())


def add(arr, typ, minmax=False):
    global blob
    arr = np.ascontiguousarray(arr, dtype=np.float32)
    while len(blob) % 4:
        blob.append(0)
    off = len(blob); blob += arr.tobytes()
    g.bufferViews.append(BufferView(buffer=0, byteOffset=off, byteLength=arr.nbytes))
    acc = Accessor(bufferView=len(g.bufferViews) - 1, componentType=5126, count=len(arr), type=typ)
    if minmax:
        acc.min = [float(arr.min())]; acc.max = [float(arr.max())]
    g.accessors.append(acc)
    return len(g.accessors) - 1


done = 0
for an in g.animations:
    if an.name not in out:
        continue
    ts, Q = out[an.name]
    ti = add(ts[:, None], 'SCALAR', True)
    have = set()
    for ch in an.channels:
        if ch.target.path == 'rotation' and ch.target.node in cid:
            i = cid.index(ch.target.node)
            an.samplers.append(AnimationSampler(input=ti, output=add(Q[:, i], 'VEC4'), interpolation='LINEAR'))
            ch.sampler = len(an.samplers) - 1; done += 1; have.add(ch.target.node)
    assert have == set(cid[:]) or have >= set(cid[2:]), (an.name, have)
g.buffers[0].byteLength = len(blob)
g.set_binary_blob(bytes(blob)); g.save(OUT)
print('TAILFLOOR channels', done, json.dumps(rep))
