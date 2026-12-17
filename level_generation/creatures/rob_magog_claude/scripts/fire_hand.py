#!/usr/bin/env python3
"""Fire-hand carry (gltf venv): Maestro's Magog King holds a flame on his upturned right palm in every stand and walk
frame (xm1077 standing_views, attack_front frame 1). In the idle and walk clips the right upper arm, forearm and hand
are blended (W) toward one carry pose held relative to the clavicle: upper arm down and a little forward, elbow bent
about 95 deg so the forearm points forward, palm up. The pose is built in the rest frame by aligning each bone's rest
direction and elbow hinge to the targets; the palm's supination is split 60 % forearm, 40 % hand (less wrist
wrapping). Runs before half_keys.py (its helpers follow the main joints). Args: <in glb> <out glb>"""
import json, sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Rot
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model, slerp
from pygltflib import GLTF2, Accessor, BufferView, AnimationSampler
IN, OUT = sys.argv[1:3]
CLIPS = {'Standing': 0.9, 'Fidget': 0.85, 'Fidget2': 0.85, 'Walking': 0.85, 'Backpedal': 0.85}
U_DIR = (-0.42, -0.89, 0.16); F_DIR = (-0.50, 0.55, 0.67); PALM_UP = (0.22, 1.0, 0.0)
TWIST_FOREARM = 0.6
here = Path(__file__).resolve().parents[1]
fist = json.load(open(here.parent / 'rob_devil_claude' / 'work' / 'fist.json'))
m = Model(Glb(IN)); doc = m.glb.json; names = [n.get('name') for n in doc['nodes']]
idx = {n: names.index(n) for n in ('Bip01 R Clavicle', 'Bip01 R UpperArm', 'Bip01 R Forearm', 'Bip01 R Hand')}
W0 = m.world({})


def unit(v):
    v = np.asarray(v, float); return v / np.linalg.norm(v)


def rot3(n):
    M = W0[idx[n]][:3, :3]; return M / np.linalg.norm(M, axis=0)


def pos(n):
    return W0[idx[n]][:3, 3]


def frame(a, h):
    a = unit(a); h = unit(h - a * a.dot(h)); return np.stack([a, h, np.cross(a, h)], 1)


def align(a0, h0, a1, h1):
    return frame(a1, h1) @ frame(a0, h0).T


sh, el, wr = pos('Bip01 R UpperArm'), pos('Bip01 R Forearm'), pos('Bip01 R Hand')
a0u, a0f = unit(el - sh), unit(wr - el)
h0 = np.cross(a0u, a0f)
h0 = unit(h0) if np.linalg.norm(h0) > 0.17 else unit(np.cross(a0u, [0, 0, 1]))
if h0.dot(unit(np.cross(a0u, [0, 0, 1]))) < 0:
    h0 = -h0
u, f = unit(U_DIR), unit(F_DIR); h = unit(np.cross(u, f))
Ru = align(a0u, h0, u, h)
Rf = align(a0f, h0, f, h)
# palm: the rest palm normal carried by the forearm, then twisted about f to face up
ph0, pn0 = unit(fist['palm_h']), unit(fist['palm_n'])
pn_carried = Rf @ pn0; up = unit(np.asarray(PALM_UP) - f * f.dot(PALM_UP)); pnc = unit(pn_carried - f * f.dot(pn_carried))
tau = np.arctan2(np.cross(pnc, up).dot(f), pnc.dot(up))
Rf = Rot.from_rotvec(f * tau * TWIST_FOREARM).as_matrix() @ Rf
Rh = Rot.from_rotvec(f * tau * (1 - TWIST_FOREARM)).as_matrix() @ Rf
Wu = Ru @ rot3('Bip01 R UpperArm'); Wf = Rf @ rot3('Bip01 R Forearm'); Wh = Rh @ rot3('Bip01 R Hand')
L = {'Bip01 R UpperArm': rot3('Bip01 R Clavicle').T @ Wu, 'Bip01 R Forearm': Wu.T @ Wf, 'Bip01 R Hand': Wf.T @ Wh}
Lq = {k: Rot.from_matrix(v).as_quat() for k, v in L.items()}
# an open, slightly cupped palm under the flame: the four right fingers toward their rest (straight) rotation
FINGERS = {f'Bip01 R {f}{k}': 0.75 for f in ('Index', 'Middle', 'Ring', 'Pinky') for k in (1, 2, 3)}
for k in FINGERS:
    Lq[k] = np.asarray(doc['nodes'][names.index(k)].get('rotation', [0, 0, 0, 1]), float)
pal = Rh @ pn0
print('FIREHAND twist deg', round(float(np.degrees(tau)), 1), 'palm normal', pal.round(2).tolist(),
      'elbow deg', round(float(np.degrees(np.arccos(np.clip(u.dot(f), -1, 1)))), 1))

g = GLTF2().load(IN); blob = bytearray(g.binary_blob())


def add(arr, typ):
    global blob
    arr = np.ascontiguousarray(arr, dtype=np.float32)
    while len(blob) % 4:
        blob.append(0)
    off = len(blob); blob += arr.tobytes()
    g.bufferViews.append(BufferView(buffer=0, byteOffset=off, byteLength=arr.nbytes))
    g.accessors.append(Accessor(bufferView=len(g.bufferViews) - 1, componentType=5126, count=len(arr), type=typ))
    return len(g.accessors) - 1


done = []
for an in g.animations:
    if an.name not in CLIPS:
        continue
    for ch in an.channels:
        nm = names[ch.target.node]
        if ch.target.path != 'rotation' or nm not in Lq:
            continue
        w = CLIPS[an.name] * FINGERS.get(nm, 1.0)
        smp = an.samplers[ch.sampler]
        q = m.glb.accessor(smp.output).astype(float)
        q = q / np.linalg.norm(q, axis=1, keepdims=True)
        tq = Lq[nm] if np.dot(Lq[nm], q[0]) >= 0 else -Lq[nm]
        out = np.array([slerp(k if np.dot(k, tq) >= 0 else -k, tq, w) for k in q])
        an.samplers.append(AnimationSampler(input=smp.input, output=add(out, 'VEC4'), interpolation=smp.interpolation))
        ch.sampler = len(an.samplers) - 1; done.append((an.name, nm))
g.buffers[0].byteLength = len(blob)
g.set_binary_blob(bytes(blob)); g.save(OUT)
print('FIREHAND channels', len(done), sorted(set(c for c, _ in done)))
