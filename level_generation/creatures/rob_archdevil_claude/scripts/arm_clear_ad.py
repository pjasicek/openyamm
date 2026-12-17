#!/usr/bin/env python3
"""Hands out of the body in the Archdevil's fall (gltf venv; a2, after arm_bump.py, which it replaces here).
Death and Dead are one fall: Dead holds Death's last pose, so a correction that is still on at Death's end is held at
the same amplitude through all of Dead (the old Death-only bump left a 9 deg pop at the hand where Dead began).
Per side: the frames where the hand (MPFB hand and fingers) is more than CONTACT inside the outer body surface (arms
and cloth panels are not the body) at 96 fps over Death and at Dead's first key; one rotation axis for the upper arm
(its parent's frame) and one for the wrist (the forearm's frame), both carrying the fingertips along a direction d;
amplitude = a raised-cosine window with RAMP seconds of ramp before the first contact and, if the contact ends before
Death does, RAMP after it; upper arm 0.6 of the wrist's angle, the half-rotation helper rewritten. Candidate d: the
contact normal (depth-weighted mean), the hips' lateral axis and the pelvis's forward axis, both signs; the least
amplitude that clears every sampled frame to under CLEAR wins. A window and two constant axes cannot jitter; the fall
keeps its timing and shape. Args: <in glb> <out glb> [sides, default LR] [report json]"""
import json, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from pygltflib import GLTF2, Accessor, BufferView
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / 'claude_shared' / 'floor')); sys.path.insert(0, str(HERE.parent / 'claude_shared'))
from glb_pose import Glb, Model
from detached_parts_audit import closest_on_triangles
from outer_surface import outer_faces
src, dst = sys.argv[1:3]
SIDES = sys.argv[3] if len(sys.argv) > 3 else 'LR'
REP = sys.argv[4] if len(sys.argv) > 4 else str(HERE / 'work' / 'arm_clear.json')
CONTACT, CLEAR, RAMP = 0.008, 0.006, 0.42
D1, D2 = 'Death', 'Dead'


def qmul(a, b):
    x1, y1, z1, w1 = a; x2, y2, z2, w2 = b
    return np.array([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
                     w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2])
def qaxis(ax, a):
    return np.r_[ax * np.sin(a / 2), np.cos(a / 2)]
def qpow(q, k):
    q = q if q[3] >= 0 else -q
    ang = 2 * np.arccos(np.clip(q[3], -1, 1)); s = np.sin(ang / 2)
    ax = q[:3] / s if s > 1e-8 else np.zeros(3)
    return np.r_[ax * np.sin(ang * k / 2), np.cos(ang * k / 2)]


model = Model(Glb(src)); doc = model.glb.json
names = [n.get('name') for n in doc['nodes']]; idx = {n: i for i, n in enumerate(names)}
jn = [names[j] for j in model.joints]
P = model.primitives; USE = [k for k, pr in enumerate(P) if pr['node'] == P[0]['node'] and pr['skinned']]
tris, dom, off = [], [], 0
for k in USE:
    pr = P[k]; tris.append(pr['triangles'] + off); off += len(pr['positions'])
    dom.append(np.array([jn[pr['joints'][v][np.argmax(pr['weights'][v])]] for v in range(len(pr['positions']))]))
tris = np.concatenate(tris); dom = np.concatenate(dom)
ARM = ('Clavicle', 'UpperArm', 'Forearm', 'Hand', 'Finger', 'Thumb', 'Index', 'Middle', 'Ring', 'Pinky')
HAND = ('Hand', 'Finger', 'Thumb', 'Index', 'Middle', 'Ring', 'Pinky')
isarm = np.array([any(k in d for k in ARM) for d in dom])
cloth = np.array([d.startswith('Skirt_') for d in dom])      # a2c: the tabard counts as body (a hand through it is clipping; arm_hand_gate counts it)
rest = np.concatenate([model.skinned_positions(model.world({}))[k][0] for k in USE])
body = np.where(~isarm[tris].any(1) & ~cloth[tris].any(1))[0]; body = body[outer_faces(rest, tris, body)]


def skin(w):
    sp = model.skinned_positions(w); return np.concatenate([sp[k][0] for k in USE])


def depth(pts, X):
    T = X[tris[body]]; a, b, c = T[:, 0], T[:, 1], T[:, 2]
    n = np.cross(b - a, c - a); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    _, near = cKDTree((a + b + c) / 3).query(pts, k=30)
    rp = np.repeat(pts, near.shape[1], 0)
    q, _ = closest_on_triangles(rp, a[near.ravel()], b[near.ravel()], c[near.ravel()])
    d = np.linalg.norm(rp - q, axis=1).reshape(near.shape); best = d.argmin(1); rows = np.arange(len(pts))
    cp = q.reshape(*near.shape, 3)[rows, best]; nn = n[near[rows, best]]
    side = np.einsum('ij,ij->i', pts - cp, nn)
    return np.where((side < 0) & (d[rows, best] <= 0.12), -side, 0.0), nn


g = GLTF2().load(src); blob = bytearray(g.binary_blob())
def acc(i):
    a = g.accessors[i]; bv = g.bufferViews[a.bufferView]; n = {'SCALAR': 1, 'VEC4': 4, 'VEC3': 3}[a.type]
    return np.frombuffer(bytes(blob), 'f4', a.count * n, (bv.byteOffset or 0) + (a.byteOffset or 0)).reshape(a.count, n).astype(np.float64)
def put(arr):
    global blob
    while len(blob) % 4: blob.append(0)
    o_ = len(blob); d = np.asarray(arr, 'f4').tobytes(); blob += d
    g.bufferViews.append(BufferView(buffer=0, byteOffset=o_, byteLength=len(d)))
    g.accessors.append(Accessor(bufferView=len(g.bufferViews) - 1, componentType=5126, count=len(arr), type='VEC4'))
    return len(g.accessors) - 1
def tracks(clip):
    an = next(a for a in g.animations if a.name == clip); tr = {}
    for ch in an.channels:
        if ch.target.path == 'rotation':
            tr[ch.target.node] = an.samplers[ch.sampler]
    return tr


report = {}
BODY0 = body.copy()
for side in SIDES:
    tok = f' {side} '
    # a2c: the other hand counts as body (the hands clasp in the fall: fingers sank 2-2.6 cm into the other hand)
    oth = 'R' if side == 'L' else 'L'
    ohand = np.array([f' {oth} ' in d and any(k in d for k in HAND) for d in dom])
    body = np.union1d(BODY0, np.where(ohand[tris].all(1))[0])
    ua, fa, hd = idx[f'Bip01 {side} UpperArm'], idx[f'Bip01 {side} Forearm'], idx[f'Bip01 {side} Hand']
    uh = idx[f'Bip01 {side} UpperArm_h']; pa = model.parent[ua]
    rest_q = np.array(doc['nodes'][ua].get('rotation', [0, 0, 0, 1]), float)
    hv = np.where(np.array([tok in d and any(k in d for k in HAND) for d in dom]))[0]
    dur = model.clip_times(D1)[-1]
    tf = np.arange(0, dur + 1e-6, 1 / 96)
    # samples: (clip, time); Dead is a hold of Death's end, its first key stands for all of it
    nD1 = len(tf); durD = model.clip_times(D2)[-1]
    samples = [(D1, float(t)) for t in tf] + [(D2, float(t)) for t in np.arange(0, durD + 1e-6, 1 / 48)]   # a2c: every Dead frame (the tabard moves in it)
    dep = np.zeros(len(samples)); nrm = np.zeros((len(samples), 3))
    for k, (c, t) in enumerate(samples):
        X = skin(model.world(model.sample(c, t)))
        d_, nn = depth(X[hv], X); i = int(d_.argmax()); dep[k] = d_[i]; nrm[k] = nn[i]
    cont = dep > CONTACT
    print('DEPTH', side, 'Death cm', [round(float(x) * 100, 1) for x in dep[:nD1][::12]], 'Dead max', round(float(dep[nD1:].max()) * 100, 1), flush=True)
    if not cont.any():
        print('CLEAR', side, 'no contact'); report[side] = {'before_cm': round(float(dep.max()) * 100, 1)}; continue
    kc = np.where(cont)[0]; k0 = int(kc[0]); kw = int(dep.argmax())
    t0 = samples[k0][1] if samples[k0][0] == D1 else dur
    to_end = bool(cont[nD1 - 1] or cont[nD1 - 2] or cont[nD1:].any())   # contact as Death ends or in Dead: hold through Dead
    t1 = dur if to_end else samples[int(kc[-1])][1]
    Rin = max(min(RAMP, t0 - 0.02), 0.1); Rout = max(min(RAMP, dur - t1 - 0.03), 0.1)
    def window(c, t):
        if c == D2:
            return 1.0 if to_end else 0.0
        u = np.clip((t - (t0 - Rin)) / Rin, 0, 1)
        v = 1.0 if to_end else np.clip(((t1 + Rout) - t) / Rout, 0, 1)
        return float((0.5 - 0.5 * np.cos(np.pi * u)) * (0.5 - 0.5 * np.cos(np.pi * v)))
    cw, ct = samples[kw]
    w = model.world(model.sample(cw, ct))
    S, W = w[ua][:3, 3], w[hd][:3, 3]
    X = skin(w); tip = X[hv[int(depth(X[hv], X)[0].argmax())]]
    def frame(n):
        r = w[n][:3, :3]; return r / np.linalg.norm(r, axis=0)
    wts = dep * cont; nmean = (nrm * wts[:, None]).sum(0); nmean /= max(np.linalg.norm(nmean), 1e-9)
    lat = w[idx['Bip01 L Thigh']][:3, 3] - w[idx['Bip01 R Thigh']][:3, 3]; lat /= np.linalg.norm(lat)
    spine = w[idx['Bip01 Spine1']][:3, 3] - w[idx['Bip01 Pelvis']][:3, 3]
    fwd = np.cross(lat, spine); fwd /= max(np.linalg.norm(fwd), 1e-9)       # the belly's side (+z standing)
    cands = {'normal': nmean, 'lateral': lat if side == 'L' else -lat, 'forward': fwd}
    span = [s for s in samples[:nD1:2] if window(*s) > 0] + samples[nD1::2]
    best = None
    for cname, dvec in cands.items():
        for sgn in (1, -1):
            dd = dvec * sgn
            a1 = np.cross(tip - S, dd); a1 /= max(np.linalg.norm(a1), 1e-9)
            a2 = np.cross(tip - W, dd); a2 /= max(np.linalg.norm(a2), 1e-9)
            axu = frame(pa).T @ a1; axh = frame(fa).T @ a2       # constant in the parents' frames
            for amp in np.radians(np.arange(3, 40, 3)):
                worst = 0.0
                for c, tq in span:
                    loc = model.sample(c, tq); b = window(c, tq) * amp
                    q1 = qmul(qaxis(axu, b * 0.6), loc[ua][1]); q2 = qmul(qaxis(axh, b), loc[hd][1])
                    l2 = dict(loc); l2[ua] = (loc[ua][0], q1) + tuple(loc[ua][2:]); l2[hd] = (loc[hd][0], q2) + tuple(loc[hd][2:])
                    r_ = rest_q * np.array([-1, -1, -1, 1]); l2[uh] = (loc[uh][0], qmul(rest_q, qpow(qmul(r_, q1), 0.5))) + tuple(loc[uh][2:])
                    Xq = skin(model.world(l2)); worst = max(worst, float(depth(Xq[hv], Xq)[0].max()))
                    if best is not None and worst > best[0][0] and worst > CLEAR:
                        break
                score = (round(max(worst, CLEAR), 4), amp)
                if best is None or score < best[0]:
                    best = (score, cname, sgn, float(np.degrees(amp)), worst, axu, axh)
                if worst < CLEAR:
                    break
    _, cname, sgn, ampd, wc, ax_ua, ax_hd = best
    amp = np.radians(ampd)
    for clip in (D1, D2):
        tr = tracks(clip); ts = acc(tr[ua].input)[:, 0]
        if tr[hd].input != tr[ua].input or tr[uh].input != tr[ua].input:
            raise SystemExit(f'{clip}: arm tracks do not share key times')
        Qua, Qh, Quh = acc(tr[ua].output).copy(), acc(tr[hd].output).copy(), acc(tr[uh].output).copy()
        for k, t in enumerate(ts):
            b = window(clip, float(t)) * amp
            Qua[k] = qmul(qaxis(ax_ua, b * 0.6), Qua[k]); Qh[k] = qmul(qaxis(ax_hd, b), Qh[k])
            r_ = rest_q * np.array([-1, -1, -1, 1]); Quh[k] = qmul(rest_q, qpow(qmul(r_, Qua[k]), 0.5))
        tr[ua].output = put(Qua); tr[hd].output = put(Qh); tr[uh].output = put(Quh)
    report[side] = dict(before_cm=round(float(dep.max()) * 100, 1), window=[round(float(t0), 2), round(float(t1), 2)],
                        held_through_dead=to_end, direction=cname, sign=sgn, amp_deg=ampd, after_cm=round(wc * 100, 1))
    print('CLEAR', side, report[side], flush=True)
    g.buffers[0].byteLength = len(blob); g.set_binary_blob(bytes(blob)); g.save(dst)
    model = Model(Glb(dst)); doc = model.glb.json
fixed = 0
for an in g.animations:
    for ch in an.channels:
        if ch.target.path != 'rotation': continue
        sm = an.samplers[ch.sampler]; Q = acc(sm.output)
        if ((Q[1:] * Q[:-1]).sum(1) < 0).any():
            Q = Q.copy()
            for i in range(1, len(Q)):
                if (Q[i] * Q[i - 1]).sum() < 0: Q[i] = -Q[i]
            sm.output = put(Q); fixed += 1
print('SIGNS fixed', fixed)
g.buffers[0].byteLength = len(blob); g.set_binary_blob(bytes(blob)); g.save(dst)
json.dump(report, open(REP, 'w'), indent=1)
