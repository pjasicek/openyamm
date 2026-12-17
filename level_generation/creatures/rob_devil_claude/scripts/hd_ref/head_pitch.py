#!/usr/bin/env python3
"""Head-butt layer on MM9 GEZZAMPT's Hattack1 (our AttackMelee): Maestro's attack is a head butt (native
attack_front.png: a deep bow, the head drops, the horns lead). Adds a forward pitch about world X (glTF: the creature
faces +Z, so a positive angle about +X tips forward) to the named bones (spine, neck, head), under one cosine bell
centred on the clip's lowest head moment (the contact). Each rotation is applied in world space and folded back into
the bone's local rotation with its parent's original world rotation (pitches about one world axis commute, so a chain
adds up), keeping the clip's own motion; the feet are not touched. Run before half_keys.py.
Args: <in glb> <out glb> <clip> <half width s> <bone=deg> [<bone=deg> ...]   (bone names without the 'Bip01 ' prefix)"""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model, matrix_quaternion, quaternion_matrix
from pygltflib import GLTF2
IN, OUT, CLIP, HW = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
BONES = [('Bip01 ' + b.split('=')[0], float(b.split('=')[1])) for b in sys.argv[5:]]
m = Model(Glb(IN)); names = [n.get('name') for n in m.glb.json['nodes']]; ix = {n: i for i, n in enumerate(names)}
g = GLTF2().load(IN); blob = bytearray(g.binary_blob())


def read(acc):
    a = g.accessors[acc]; bv = g.bufferViews[a.bufferView]
    w = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}[a.type]
    off = (bv.byteOffset or 0) + (a.byteOffset or 0)
    return np.frombuffer(bytes(blob[off:off + 4 * w * a.count]), 'f4').reshape(a.count, w).copy(), off


def rx(deg):
    t = np.radians(deg); c, s = np.cos(t), np.sin(t)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


an = next(a for a in g.animations if a.name == CLIP)
head_i = ix['Bip01 Head']
out = {}
for bone, deg in BONES:
    ch = next(c for c in an.channels if c.target.node == ix[bone] and c.target.path == 'rotation')
    s = an.samplers[ch.sampler]
    ts, _ = read(s.input); ts = ts[:, 0]
    q, qoff = read(s.output)
    Ws = [m.world(m.sample(CLIP, float(t))) for t in ts]
    hy = np.array([W[head_i][1, 3] for W in Ws])
    tc = float(ts[int(np.argmin(hy))])
    env = np.where(np.abs(ts - tc) < HW, 0.5 * (1 + np.cos(np.pi * (ts - tc) / HW)), 0.0)
    par = m.parent[ix[bone]]
    for k, W in enumerate(Ws):
        Rp = W[par][:3, :3]; Rp = Rp / np.linalg.norm(Rp, axis=0)
        L = quaternion_matrix(q[k] / np.linalg.norm(q[k]))[:3, :3]
        q[k] = matrix_quaternion(Rp.T @ rx(deg * env[k]) @ Rp @ L)
    for k in range(1, len(q)):
        if q[k] @ q[k - 1] < 0: q[k] *= -1
    blob[qoff:qoff + q.nbytes] = q.astype('f4').tobytes()
    out[bone] = dict(contact=round(tc, 3), keys=len(ts), peak=deg)
g.set_binary_blob(bytes(blob)); g.save(OUT)
print('PITCH', CLIP, json.dumps(out))
