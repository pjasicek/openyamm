#!/usr/bin/env python3
"""Tail keys for the Horned Demon (our own chain Tail1..TailN under Bip01 Pelvis; MM9 GEZZAMPT has no tail).

Per clip, on the pelvis key times: every tail bone's world direction follows the direction its parent carries
(the rest pose ridden rigidly) through a damped lag that grows toward the tip (follow-through, no new gesture), then a
floor rule: a joint may not sink below its clearance (the tail's radius there), so the tip drags along the ground as
on Maestro's frames instead of passing through it. Loops are simulated three times over and the last cycle kept
(its seam residual spread over the cycle). Keys replace any earlier tail channels.
Args: <in glb> <out glb> <config json>  (config: lag per joint root..tip, clearance root..tip, loops, floor)"""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model, matrix_quaternion, quaternion_matrix
from pygltflib import GLTF2, Accessor, BufferView, AnimationSampler, AnimationChannel, AnimationChannelTarget
IN, OUT, CFG = sys.argv[1:4]
cfg = json.load(open(CFG))
m = Model(Glb(IN)); doc = m.glb.json; names = [n.get('name') for n in doc['nodes']]; ix = {n: i for i, n in enumerate(names)}
tail = sorted([n for n in names if n and n.startswith('Tail')], key=lambda s: int(s[4:]))
NT = len(tail)
g = GLTF2().load(IN); blob = bytearray(g.binary_blob())


def add(arr, typ):
    global blob
    while len(blob) % 4: blob.append(0)
    o = len(blob); d = arr.astype('f4').tobytes(); blob += d
    g.bufferViews.append(BufferView(buffer=0, byteOffset=o, byteLength=len(d)))
    g.accessors.append(Accessor(bufferView=len(g.bufferViews) - 1, componentType=5126, count=len(arr), type=typ))
    return len(g.accessors) - 1


def rot_between(a, b):
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b)
    v = np.cross(a, b); c = float(a @ b); s = np.linalg.norm(v)
    if s < 1e-9: return np.eye(3)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K * ((1 - c) / s ** 2)


lag = np.interp(np.linspace(0, 1, NT), np.linspace(0, 1, len(cfg['lag'])), cfg['lag'])
clr = np.interp(np.linspace(0, 1, NT + 1), np.linspace(0, 1, len(cfg['clearance'])), cfg['clearance'])
FLOOR = cfg.get('floor', 0.0)
loops = set(cfg.get('loops', []))
# rest: each bone's local translation (offset of the joint in its parent) and rest local rotation
rest_t = [m.rest[ix[t]][0].copy() for t in tail]
rest_q = [m.rest[ix[t]][1].copy() for t in tail]
# the bone direction of tail i in its own local frame: toward the next joint (the last bone keeps its predecessor's)
dir_local = []
for i in range(NT):
    if i + 1 < NT:
        dl = rest_t[i + 1]
    else:
        dl = rest_t[i]
        dl = quaternion_matrix(rest_q[i])[:3, :3].T @ dl if False else dl
    dir_local.append(dl / np.linalg.norm(dl))
seglen = [np.linalg.norm(rest_t[i + 1]) for i in range(NT - 1)] + [np.linalg.norm(rest_t[NT - 1]) * 0.9]
rep = {}
for an in g.animations:
    pel = next(c for c in an.channels if names[c.target.node] == 'Bip01 Pelvis')
    tin = an.samplers[pel.sampler].input
    a = g.accessors[tin]; bv = g.bufferViews[a.bufferView]
    off = (bv.byteOffset or 0) + (a.byteOffset or 0)
    ts = np.frombuffer(bytes(blob[off:off + 4 * a.count]), 'f4').copy()
    Ws = [m.world(m.sample(an.name, float(t))) for t in ts]
    parent0 = m.parent[ix[tail[0]]]
    nf = len(ts)
    reps = 3 if an.name in loops else 1
    dt = np.diff(ts).mean() if nf > 1 else 1 / 30
    k_scale = min(1.0, dt * 30)
    D = None
    out_q = np.zeros((nf, NT, 4))
    clamps = 0
    for rr in range(reps):
        for f in range(nf):
            Wp = Ws[f][parent0]
            Rpar = Wp[:3, :3].copy(); ppos = Wp[:3, 3].copy()
            Rpar /= np.linalg.norm(Rpar, axis=0)
            if D is None:
                D = []
                R = Rpar
                for i in range(NT):
                    R = R @ quaternion_matrix(rest_q[i])[:3, :3]
                    D.append(R @ dir_local[i])
                D = np.array(D)
            R = Rpar; pos = ppos + Rpar @ rest_t[0]
            for i in range(NT):
                Rrest = R @ quaternion_matrix(rest_q[i])[:3, :3]       # rigid ride
                want = Rrest @ dir_local[i]
                k = 1 - (1 - lag[i]) ** k_scale
                d = D[i] + k * (want - D[i]); d /= np.linalg.norm(d)
                # floor: the joint at the end of this bone keeps its clearance
                L = seglen[i]; need = (FLOOR + clr[i + 1] - pos[1]) / L
                if d[1] < need:
                    h = d.copy(); h[1] = 0; hn = np.linalg.norm(h)
                    h = h / hn if hn > 1e-6 else np.array([0, 0, -1.0])
                    yy = min(need, 0.95); d = h * np.sqrt(max(0.0, 1 - yy * yy)); d[1] = yy
                    if rr == reps - 1: clamps += 1
                D[i] = d
                Rnew = rot_between(want, d) @ Rrest
                Lr = R.T @ Rnew
                if rr == reps - 1:
                    out_q[f, i] = matrix_quaternion(Lr)
                R = Rnew
                pos = pos + d * L
    for i in range(NT):
        for f in range(1, nf):
            if out_q[f, i] @ out_q[f - 1, i] < 0: out_q[f, i] *= -1
    if an.name in loops and nf > 2:
        # spread the seam residual: blend the last frames toward frame 0 over the cycle
        for i in range(NT):
            d0 = out_q[0, i] if out_q[0, i] @ out_q[-1, i] >= 0 else -out_q[0, i]
            res = d0 - out_q[-1, i]
            w = np.linspace(0, 1, nf)[:, None]
            out_q[:, i] = out_q[:, i] + w * res
            out_q[:, i] /= np.linalg.norm(out_q[:, i], axis=1, keepdims=True)
    tn = {ix[t] for t in tail}
    an.channels = [c for c in an.channels if c.target.node not in tn]
    for i, t in enumerate(tail):
        s = len(an.samplers); an.samplers.append(AnimationSampler(input=tin, output=add(out_q[:, i], 'VEC4'), interpolation='LINEAR'))
        an.channels.append(AnimationChannel(sampler=s, target=AnimationChannelTarget(node=ix[t], path='rotation')))
    rep[an.name] = clamps
g.buffers[0].byteLength = len(blob); g.set_binary_blob(bytes(blob)); g.save(OUT)
print('TAIL keys', NT, 'bones; floor clamps per clip', json.dumps(rep))
