#!/usr/bin/env python3
"""Digitigrade leg IK for a gait loop on the donor clips (coordinator, round 2: Running's hooves floated 6-15 cm on our
longer legs, and grounding the keys bobbed the pelvis 8-17 cm against MM9's 2 cm).

Per key of CLIP (resampled to the clip's key times):
1. pelvis: its vertical travel scaled to at most BOB m peak to peak around its mean, and the mean lowered by DROP
   (default: the median height of the legs' lowest points over the contact keys, so a typical contact needs no reach);
2. contacts: a foot is planted while MM9's own foot joint (REF glb, same clip and timing) is within CONTACT m of its
   lowest; there the target puts the hoof's lowest skinned point on the floor (y = 0), keeping the foot's x and z;
   between contacts the vertical correction is interpolated (smoothstep) from the neighbouring contacts, never below
   the floor;
3. IK: thigh and calf are solved as a two-bone chain from the hip to the hock (HorseLink head), the knee kept in its
   original bend plane; the HorseLink (cannon) and the hoof keep their world rotation, so the hoof's tilt is MM9's.
Writes new keys for the Pelvis translation and the Thigh, Calf and HorseLink rotations (other channels untouched).
Run before half_keys.py. Args: <in glb> <out glb> <clip> <ref glb> [--bob 0.025] [--drop auto|m] [--contact 0.02]"""
import argparse, json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model, matrix_quaternion
from pygltflib import GLTF2, BufferView, Accessor, AnimationSampler

ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('dst'); ap.add_argument('clip'); ap.add_argument('ref')
ap.add_argument('--bob', type=float, default=0.025); ap.add_argument('--drop', default='auto')
ap.add_argument('--contact', type=float, default=0.02)
A = ap.parse_args()
m = Model(Glb(A.src)); r = Model(Glb(A.ref))
names = [n.get('name') for n in m.glb.json['nodes']]; ix = {n: i for i, n in enumerate(names)}
rnames = [n.get('name') for n in r.glb.json['nodes']]; rix = {n: i for i, n in enumerate(rnames)}
B = 'Bip01 '
times = np.array(m.clip_times(A.clip)); T = times[-1]
poses = [m.world(m.sample(A.clip, float(t))) for t in times]
rposes = [r.world(r.sample(A.clip, float(t))) for t in np.clip(times, 0, r.clip_times(A.clip)[-1])]
rot = lambda M: M[:3, :3] / np.linalg.norm(M[:3, :3], axis=0)
pel = ix[B + 'Pelvis']

# hoof vertices per side: dominant joint is that side's Foot (or its helper)
hoof = {}
for s in 'LR':
    want = {m.joints.index(ix[B + f'{s} Foot'])} | ({m.joints.index(ix[B + f'{s} Foot_h'])} if B + f'{s} Foot_h' in ix else set())
    hoof[s] = [(pi, np.isin(p['joints'][np.arange(len(p['joints'])), p['weights'].argmax(1)], list(want)))
               for pi, p in enumerate(m.primitives) if p['skinned']]


def hoof_low(W, s):
    pos = m.skinned_positions(W)
    return min(float(pos[pi][0][mask][:, 1].min()) for pi, mask in hoof[s] if mask.any())


# 1. contacts from MM9
contact = {}
for s in 'LR':
    fy = np.array([P[rix[B + f'{s} Foot']][1, 3] for P in rposes])
    contact[s] = fy < fy.min() + A.contact
# 2. pelvis curve
py = np.array([P[pel][1, 3] for P in poses]); mean = py.mean()
gain = min(1.0, A.bob / max(np.ptp(py), 1e-6))
lows = {s: np.array([hoof_low(P, s) for P in poses]) for s in 'LR'}
drop = float(np.median(np.concatenate([lows[s][contact[s]] for s in 'LR']))) if A.drop == 'auto' else float(A.drop)
newy = mean + (py - mean) * gain - drop
dp = newy - py                                    # world vertical move of the pelvis per key
# 3. per side targets and IK
par = m.parent
out_rot = {}; report = {'gain': round(gain, 3), 'drop': round(drop, 3), 'contacts': {s: int(contact[s].sum()) for s in 'LR'}}
for s in 'LR':
    th, ca, hl, ft = (ix[B + f'{s} {n}'] for n in ('Thigh', 'Calf', 'HorseLink', 'Foot'))
    fy = np.array([P[ft][1, 3] for P in poses]) + dp
    lowc = lows[s] + dp                           # hoof lowest after the pelvis move (legs unchanged)
    need = np.where(contact[s], -lowc, np.nan)    # vertical correction at contacts
    k = np.nonzero(contact[s])[0]
    corr = np.zeros(len(times))
    for i in range(len(times)):
        if contact[s][i]:
            corr[i] = need[i]; continue
        # neighbouring contacts (periodic)
        prev = k[k < i]; nxt = k[k > i]
        a = prev[-1] if len(prev) else k[-1] - len(times) + 1
        b = nxt[0] if len(nxt) else k[0] + len(times) - 1
        u = (i - a) / max(b - a, 1); u = u * u * (3 - 2 * u)
        corr[i] = need[a % (len(times) - 1)] * (1 - u) + need[b % (len(times) - 1)] * u
    corr = np.maximum(corr, -lowc)                # never below the floor
    out_rot[s] = []
    worst = 0.0
    for i, P in enumerate(poses):
        H = P[th][:3, 3] + [0, dp[i], 0]; K0 = P[ca][:3, 3] + [0, dp[i], 0]; A0 = P[hl][:3, 3] + [0, dp[i], 0]
        F0 = P[ft][:3, 3] + [0, dp[i], 0]
        tgtA = A0 + [0, corr[i], 0]                # the hock moves with the foot: cannon and hoof keep their rotation
        a = np.linalg.norm(K0 - H); b = np.linalg.norm(A0 - K0)
        dvec = tgtA - H; d = np.linalg.norm(dvec)
        d = np.clip(d, abs(a - b) + 1e-4, (a + b) * 0.999)
        worst = max(worst, d / (a + b))
        u = dvec / np.linalg.norm(dvec)
        v = (K0 - H) - u * np.dot(K0 - H, u); v /= np.linalg.norm(v)
        ca_ = (a * a + d * d - b * b) / (2 * a * d); sa = np.sqrt(max(0.0, 1 - ca_ * ca_))
        K1 = H + a * (ca_ * u + sa * v); A1 = H + d * u

        def turn(x, y):
            x = x / np.linalg.norm(x); y = y / np.linalg.norm(y); c = np.cross(x, y); sn = np.linalg.norm(c)
            if sn < 1e-9: return np.eye(3)
            c /= sn; ang = np.arctan2(sn, np.dot(x, y))
            Kx = np.array([[0, -c[2], c[1]], [c[2], 0, -c[0]], [-c[1], c[0], 0]])
            return np.eye(3) + np.sin(ang) * Kx + (1 - np.cos(ang)) * Kx @ Kx
        Rth = turn(K0 - H, K1 - H) @ rot(P[th])
        Rca = turn(A0 - K0, A1 - K1) @ rot(P[ca])
        Rhl = rot(P[hl])
        Rpar = rot(P[par[th]])
        out_rot[s].append((Rpar.T @ Rth, Rth.T @ Rca, Rca.T @ Rhl))
    report[s] = {'reach_max': round(worst, 3), 'corr_cm': [round(float(corr.min()) * 100, 1), round(float(corr.max()) * 100, 1)]}

# ---- write: new samplers on the clip's key times for Pelvis translation and the leg rotations
g = GLTF2().load(A.src); blob = bytearray(g.binary_blob())


def add(arr, typ):
    while len(blob) % 4: blob.append(0)
    a = np.ascontiguousarray(arr.astype('f4'))
    g.bufferViews.append(BufferView(buffer=0, byteOffset=len(blob), byteLength=a.nbytes)); blob.extend(a.tobytes())
    acc = Accessor(bufferView=len(g.bufferViews) - 1, componentType=5126, count=len(a), type=typ)
    if typ == 'SCALAR': acc.min = [float(a.min())]; acc.max = [float(a.max())]
    g.accessors.append(acc); return len(g.accessors) - 1


an = next(x for x in g.animations if x.name == A.clip)
tin = add(times.reshape(-1, 1), 'SCALAR')


def set_channel(node, path, values):
    ch = next(c for c in an.channels if c.target.node == node and c.target.path == path)
    an.samplers.append(AnimationSampler(input=tin, output=add(values, 'VEC4' if path == 'rotation' else 'VEC3'),
                                        interpolation='LINEAR'))
    ch.sampler = len(an.samplers) - 1


# pelvis translation: local = parent-space; the world vertical move in parent space
Ppar = [P[par[pel]][:3, :3] for P in poses]
tl = np.array([m.sample(A.clip, float(t)).get(pel, m.rest[pel])[0] for t in times], float)
tl = np.array([tl[i] + np.linalg.solve(Ppar[i], np.array([0, dp[i], 0])) for i in range(len(times))])
set_channel(pel, 'translation', tl)
for s in 'LR':
    for j, n in enumerate(('Thigh', 'Calf', 'HorseLink')):
        q = np.array([matrix_quaternion(R[j]) for R in out_rot[s]])
        for i in range(1, len(q)):
            if np.dot(q[i], q[i - 1]) < 0: q[i] = -q[i]
        set_channel(ix[B + f'{s} {n}'], 'rotation', q)
g.set_binary_blob(bytes(blob)); g.save(A.dst)
report['pelvis_bob_cm'] = round(float(np.ptp(newy)) * 100, 1)
print('LEGIK ' + A.clip + ' ' + json.dumps(report))
