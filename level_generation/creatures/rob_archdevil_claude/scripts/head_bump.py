#!/usr/bin/env python3
"""Death head clearance: MM9's Death throws the head far back, and our out-then-up horns and fuller skull then sink
33 mm into the nape (run_gates head_penetration_mm, 0.79 s). A pitch-forward bump over a window, shared by Xneckbase
(40 %) and Xheadpiv (60 %), about each bone's bind lateral axis, smoothstep in and out; the throw-back stays, only
less of it. Args: <in glb> <out glb> [clip t0 t1 t2 t3 degrees]   (ramp up t0->t1, hold, ramp down t2->t3)"""
import sys
from pathlib import Path
import numpy as np
from pygltflib import GLTF2
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
IN, OUT = sys.argv[1], sys.argv[2]
CLIP, T0, T1, T2, T3, DEG = (sys.argv[3:9] if len(sys.argv) > 8 else ['Death', 0.4, 0.62, 0.95, 1.25, 18])
T0, T1, T2, T3, DEG = map(float, (T0, T1, T2, T3, DEG))
SHARE = {'Xneckbase': 0.4, 'Xheadpiv': 0.6}
m = Model(Glb(IN)); W0 = m.world({})
g = GLTF2().load(IN); blob = bytearray(g.binary_blob())
names = [n.name for n in g.nodes]; ix = {n: i for i, n in enumerate(names)}


def qmul(a, b):
    x1, y1, z1, w1 = a; x2, y2, z2, w2 = b
    return np.array([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
                     w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2])


def env(t):
    if t <= T0 or t >= T3: return 0.0
    a = min(1.0, (t - T0) / (T1 - T0)) if t < T1 else (1.0 if t <= T2 else (T3 - t) / (T3 - T2))
    return a * a * (3 - 2 * a)


an = next(a for a in g.animations if a.name == CLIP)
for b, share in SHARE.items():
    node = ix[b]
    ch = next(c for c in an.channels if c.target.node == node and c.target.path == 'rotation')
    s = an.samplers[ch.sampler]
    ai = g.accessors[s.input]; bi = g.bufferViews[ai.bufferView]; oi = (bi.byteOffset or 0) + (ai.byteOffset or 0)
    ts = np.frombuffer(bytes(blob[oi:oi + 4 * ai.count]), 'f4')
    ao = g.accessors[s.output]; bo = g.bufferViews[ao.bufferView]; oo = (bo.byteOffset or 0) + (ao.byteOffset or 0)
    q = np.frombuffer(bytes(blob[oo:oo + 16 * ao.count]), 'f4').reshape(-1, 4).astype(float).copy()
    ax = W0[node][:3, :3].T @ np.array([1.0, 0, 0]); ax /= np.linalg.norm(ax)   # glTF +X: the body's lateral axis
    for i, t in enumerate(ts):
        a = np.radians(DEG) * share * env(float(t))
        q[i] = qmul(q[i], np.r_[ax * np.sin(a / 2), np.cos(a / 2)])
    blob[oo:oo + 16 * ao.count] = q.astype("f4").tobytes()
g.set_binary_blob(bytes(blob)); g.save(OUT)
m2 = Model(Glb(OUT)); hd = ix['Xhead']
for t in (0.6, 0.79, 1.0):
    f0 = m.world(m.sample(CLIP, t))[hd][:3, :3] @ np.array([0, 1.0, 0]); f1 = m2.world(m2.sample(CLIP, t))[hd][:3, :3] @ np.array([0, 1.0, 0])
    print(f'HEADBUMP {CLIP} t {t} head up-axis before {np.round(f0, 2)} after {np.round(f1, 2)}')
