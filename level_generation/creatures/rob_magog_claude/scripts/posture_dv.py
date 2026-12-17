#!/usr/bin/env python3
"""Baa devil: copy of rob_horned_demon_claude posture_layer.py (STAGE1DEMON names, its one-shots). Upright posture layer (coordinator, round 2): MM9 GEZZAMPT's idle is a deep crouch (pelvis 1.10 m, trunk lean
+10..15 deg), Maestro stands upright with a straight back and a slight digitigrade bend (our bind pose, fitted to his
frames: pelvis 1.21 m, lean -5 deg). Per bone, a constant local delta D = q0^-1 * slerp(q0, q_bind, s) is taken from
Standing's first key (q0) toward the bind rotation, by the bone's share s, and multiplied onto every key
(q' = q * D^w), so the clip keeps its own motion around the new base:
- Standing: w = 1 throughout;
- one-shots that start and end at the idle (STARTEND): w eases from 1 to 0 over the first RAMP s and back to 1 over
  the last RAMP s (smoothstep), so they leave and return to the new idle; the deaths (START) only at the start;
- loops (Walking, Running...) and Dead are untouched (the engine crossfades into them).
The feet are not solved here: floor_fix.py (--ground-loop Standing, --raise on the one-shots) puts the hooves on the
floor afterwards. Run before half_keys.py. Args: <in glb> <out glb> [bone=share ...] (defaults below)
Baa devil: the STAGE1DEMON bind itself has 44 deg knees, so blending toward it leaves the crouch in the legs; Maestro's
frames stand on slightly bent knees (about 20-25 deg). KNEE_DEG (env, default 18) is added to the legs' deltas: the
calf turns that much straighter about the knee hinge (bind axis), thigh and foot half of it back, so the sole keeps
its angle and the hip extends; floor_fix.py then lowers the raised feet onto the floor. TOEIN_DEG (default 20)
turns each foot that much inward about the vertical in every clip (the fitted feet stand toe-out ~32 deg)."""
import os
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model, slerp
from pygltflib import GLTF2
IN, OUT = sys.argv[1], sys.argv[2]
SHARE = {'Bip01 Pelvis': 0.7, 'Bip01 Spine': 0.7, 'Bip01 Spine1': 0.7, 'Bip01 Spine2': 0.7, 'Bip01 Neck': 0.5,
         'Xneckbase': 0.4, 'Xheadpiv': 0.4,
         'Bip01 L Thigh': 0.75, 'Bip01 L Calf': 0.75, 'Bip01 L Foot': 0.6,
         'Bip01 R Thigh': 0.75, 'Bip01 R Calf': 0.75, 'Bip01 R Foot': 0.6}
for a in sys.argv[3:]:
    k, v = a.rsplit('=', 1); SHARE[k] = float(v)
STARTEND = ['Fidget', 'Fidget2', 'Taunt', 'Block', 'AttackMelee', 'AttackMelee2', 'AttackRanged', 'DodgeLeft', 'DodgeRight', 'Hit', 'Hit2']
START = ['Death']
RAMP = 0.3
m = Model(Glb(IN)); names = [n.get('name') for n in m.glb.json['nodes']]; ix = {n: i for i, n in enumerate(names)}
g = GLTF2().load(IN); blob = bytearray(g.binary_blob())


def qmul(a, b):   # glTF quaternions (x, y, z, w)
    x1, y1, z1, w1 = a; x2, y2, z2, w2 = b
    return np.array([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
                     w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2])


def qinv(a):
    return np.array([-a[0], -a[1], -a[2], a[3]]) / np.dot(a, a)


def keys(an, node):
    ch = next((c for c in an.channels if c.target.node == node and c.target.path == 'rotation'), None)
    if ch is None: return None
    s = an.samplers[ch.sampler]
    ai = g.accessors[s.input]; bi = g.bufferViews[ai.bufferView]; oi = (bi.byteOffset or 0) + (ai.byteOffset or 0)
    ts = np.frombuffer(bytes(blob[oi:oi + 4 * ai.count]), 'f4').copy()
    ao = g.accessors[s.output]; bo = g.bufferViews[ao.bufferView]; oo = (bo.byteOffset or 0) + (ao.byteOffset or 0)
    q = np.frombuffer(bytes(blob[oo:oo + 16 * ao.count]), 'f4').reshape(-1, 4).copy()
    return ts, q, oo


std = next(a for a in g.animations if a.name == 'Standing')
D = {}
for b, s in SHARE.items():
    node = ix[b]; k = keys(std, node)
    q0 = k[1][0] / np.linalg.norm(k[1][0]); qb = np.array(g.nodes[node].rotation or [0, 0, 0, 1], float)
    if np.dot(q0, qb) < 0: qb = -qb
    D[node] = qmul(qinv(q0), slerp(q0, qb, s))
KNEE = np.radians(float(os.environ.get('KNEE_DEG', 18)))
W0 = m.world({})


def axis_quat(ax, a):
    ax = ax / np.linalg.norm(ax); return np.r_[ax * np.sin(a / 2), np.cos(a / 2)]


if KNEE:
    for S in 'LR':
        th, ca, fo = (ix[f'Bip01 {S} {b}'] for b in ('Thigh', 'Calf', 'Foot'))
        hip, knee, ank = W0[th][:3, 3], W0[ca][:3, 3], W0[fo][:3, 3]
        hinge = np.cross(knee - hip, ank - knee); hinge /= np.linalg.norm(hinge)   # turning by +angle bends more
        for node, a in ((th, KNEE / 2), (ca, -KNEE), (fo, KNEE / 2)):
            loc = W0[node][:3, :3].T @ hinge; loc /= np.linalg.norm(loc)
            D[node] = qmul(D[node], axis_quat(loc, a))
TOEIN = np.radians(float(os.environ.get('TOEIN_DEG', 20)))   # the fitted feet stand toe-out ~32 deg (run_gates foot_yaw)
TOE = {}                                                        # a constant turn about the vertical, every clip
if TOEIN:
    for S, sg in (('L', 1), ('R', -1)):
        fo = ix[f'Bip01 {S} Foot']
        loc = W0[fo][:3, :3].T @ np.array([0, 1.0, 0]); loc /= np.linalg.norm(loc)
        TOE[fo] = axis_quat(loc, -sg * TOEIN)
rep = {}; done = set()
for an in g.animations:
    if an.name != 'Standing' and an.name not in STARTEND + START:
        continue
    for node, d in D.items():
        k = keys(an, node)
        if k is None: continue
        ts, q, oo = k; T = ts[-1]
        if oo in done: continue          # clips sharing one sampler output (Aware = Taunt): apply once
        done.add(oo)
        if an.name == 'Standing':
            w = np.ones_like(ts)
        else:
            r = min(RAMP, 0.4 * T)
            a0 = np.clip(1 - ts / r, 0, 1); a0 = a0 * a0 * (3 - 2 * a0)
            a1 = np.clip(1 - (T - ts) / r, 0, 1); a1 = a1 * a1 * (3 - 2 * a1)
            w = np.maximum(a0, a1) if an.name in STARTEND else a0
        ident = np.array([0, 0, 0, 1.0])
        for i in range(len(q)):
            q[i] = qmul(q[i], slerp(ident, d, float(w[i])))
        for i in range(1, len(q)):
            if np.dot(q[i], q[i - 1]) < 0: q[i] = -q[i]
        blob[oo:oo + q.nbytes] = q.astype('f4').tobytes()
    rep[an.name] = 'whole' if an.name == 'Standing' else ('start+end' if an.name in STARTEND else 'start')
done2 = set()
for an in g.animations:
    for node, d in TOE.items():
        k = keys(an, node)
        if k is None: continue
        ts, q, oo = k
        if oo in done2: continue
        done2.add(oo)
        q = np.array([qmul(qi, d) for qi in q])
        blob[oo:oo + 16 * len(q)] = q.astype('f4').tobytes()
g.set_binary_blob(bytes(blob)); g.save(OUT)
print('POSTURE ' + json.dumps(rep))
