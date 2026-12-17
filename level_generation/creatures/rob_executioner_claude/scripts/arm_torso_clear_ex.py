#!/usr/bin/env python3
"""Arms out of the torso (gltf venv; the coordinator's arm-torso clearance note for the heavier Executioner).

The inflated build (inflate_ex.py: upper arms +1.5 cm, chest +0.8 cm) on the devil's MM9 clips puts the forearms and
upper arms 7-12 cm into the torso where MM9 brings them close (Block's crossed arms, the run's pumping, AttackMelee2,
Taunt, Hit, Death), against 2.5-4.8 cm on the Archdevil (arm_torso_ex.py). Per clip and side, the upper arm's track
resampled at 48 fps (its twist helper UpperArm_h with it, 0.5 rule), at each of those keys: the arm's skin (upper arm
and forearm, beyond ARMPIT of the shoulder) is measured against the torso's outer surface (pelvis, spine and neck
faces); where it is more than CLEAR inside, the upper arm turns about the shoulder by the least angle that brings it
to CLEAR, about the axis that takes the deepest points out along the torso's mean normal there (searched in 2 deg
steps to MAX; for the search each vertex turns by its share: half where the twist helper UpperArm_h leads it). Per-key rotation vectors (in the clavicle's frame): keys that
need a turn keep their own, the others ease in and out from the nearest one over WIDEN s (taper()), scaled down where
the eased turn would push that key's arm deeper than it was. Low-passing the turns (three variants tried on
2026-12-11: a Gaussian after a sliding maximum, with and without each key's own axis) cut the jitter gate's fails but
left AttackMelee2 4.5-5.6 cm deep or pushed Block to 5.9 cm, so the turns stay per key. scythe_ex.sh runs
it twice (the second pass sees what the first left). A turn found for one pose and put on keys a few frames off (the
first version) pushed the arm into the torso there.
Usage: arm_torso_clear_ex.py <in glb> <out glb> [report json]"""
import json, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from pygltflib import GLTF2, Accessor, BufferView
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / 'claude_shared' / 'floor')); sys.path.insert(0, str(HERE.parent / 'claude_shared'))
from glb_pose import Glb, Model  # noqa: E402
from detached_parts_audit import closest_on_triangles  # noqa: E402
from outer_surface import outer_faces  # noqa: E402

src, dst = sys.argv[1:3]
REP = sys.argv[3] if len(sys.argv) > 3 else str(HERE / 'work' / 'arm_torso_clear.json')
ARMPIT, CLEAR, MAX, WIDEN = 0.16, 0.035, 40.0, 0.15
TORSO = ('Pelvis', 'Spine', 'Neck')


def qmul(a, b):
    x1, y1, z1, w1 = a; x2, y2, z2, w2 = b
    return np.array([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
                     w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2])


def qinv(q):
    return np.array([-q[0], -q[1], -q[2], q[3]])


def qpow(q, k):
    q = q if q[3] >= 0 else -q
    ang = 2 * np.arccos(np.clip(q[3], -1, 1)); s = np.sin(ang / 2)
    ax = q[:3] / s if s > 1e-8 else np.zeros(3)
    return np.r_[ax * np.sin(ang * k / 2), np.cos(ang * k / 2)]


def taper(ts, rvs, mag):
    """Keys that need a turn keep their own; the others ease in and out from the nearest key that does (raised
    cosine over WIDEN s). Taking the largest turn nearby instead put one key's axis on its neighbours, which needed
    another (the arms came out worse between keys)."""
    out = rvs.copy(); need = np.where(mag > 0)[0]
    for k in np.where(mag == 0)[0]:
        j = need[np.argmin(np.abs(ts[need] - ts[k]))]
        out[k] = rvs[j] * (0.5 + 0.5 * np.cos(np.pi * min(1.0, abs(ts[j] - ts[k]) / WIDEN)))
    return out


def qrv(v):
    a = np.linalg.norm(v)
    return np.r_[v / a * np.sin(a / 2), np.cos(a / 2)] if a > 1e-12 else np.array([0, 0, 0, 1.0])


def rotm(axis, ang):
    axis = axis / np.linalg.norm(axis); K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + np.sin(ang) * K + (1 - np.cos(ang)) * K @ K


m = Model(Glb(src)); doc = m.glb.json
names = [n.get('name') for n in doc['nodes']]; ix = {n: i for i, n in enumerate(names)}; jn = [names[j] for j in m.joints]
P = m.primitives; USE = [k for k, pr in enumerate(P) if pr['node'] == P[0]['node'] and pr['skinned']]
tris, dom, off = [], [], 0
for k in USE:
    pr = P[k]; tris.append(pr['triangles'] + off); off += len(pr['positions'])
    dom.append(np.array([jn[pr['joints'][v][np.argmax(pr['weights'][v])]] for v in range(len(pr['positions']))]))
tris = np.concatenate(tris); dom = np.concatenate(dom)
rest = np.concatenate([m.skinned_positions(m.world({}))[k][0] for k in USE])
torso_v = np.array([any(t in d for t in TORSO) and 'Thigh' not in d for d in dom])
tf = np.where(torso_v[tris].sum(1) >= 2)[0]; tf = tf[outer_faces(rest, tris, tf)]
ARMK = ('UpperArm', 'Forearm', 'Hand', 'Finger', 'Thumb', 'Index', 'Middle', 'Ring', 'Pinky')
armv = {s: np.where(np.array([f' {s} ' in d and ('UpperArm' in d or 'Forearm' in d) for d in dom]))[0] for s in 'LR'}
# the share of a shoulder turn each measured vertex takes: skin led by the twist helper UpperArm_h turns half as far
# (0.5 rule). A rigid search over-promised (AttackMelee2: 4.0 cm predicted, 5.1 cm measured after the pass).
armfac = {s: np.where(np.array([d.endswith('UpperArm_h') for d in dom[armv[s]]]), 0.5, 1.0) for s in 'LR'}
moving = {s: np.where(np.array([f' {s} ' in d and any(k in d for k in ARMK) for d in dom]))[0] for s in 'LR'}


def depth_at(p, tree, a, b, c, n):
    _, near = tree.query(p, k=10)
    rp = np.repeat(p, near.shape[1], 0)
    q, _ = closest_on_triangles(rp, a[near.ravel()], b[near.ravel()], c[near.ravel()])
    d = np.linalg.norm(rp - q, axis=1).reshape(near.shape); best = d.argmin(1); rows = np.arange(len(p))
    cp = q.reshape(*near.shape, 3)[rows, best]; nn = n[near[rows, best]]
    side = np.einsum('ij,ij->i', p - cp, nn)
    dd = d[rows, best]                    # the arm-hand gate's inside test: behind the face within a 45 deg cone,
    ins = (side < 0) & (-side >= 0.7071 * dd) & (dd <= 0.06)   # at most 6 cm (edge points read as false depths)
    return np.where(ins, -side, 0.0), nn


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


def arm_state(clip, t, s):
    """Pose at t: world matrices, shoulder, the arm's skin beyond ARMPIT, the torso's outer faces (tree, corners,
    normals) and the clavicle's frame."""
    W = m.world(m.sample(clip, t))
    sp = m.skinned_positions(W); X = np.concatenate([sp[q][0] for q in USE])
    T = X[tris[tf]]; a, b, c = T[:, 0], T[:, 1], T[:, 2]
    n = np.cross(b - a, c - a); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    sh = W[ix[f'Bip01 {s} UpperArm']][:3, 3]
    v = armv[s][np.linalg.norm(X[armv[s]] - sh, axis=1) > ARMPIT]
    Cl = W[ix[f'Bip01 {s} Clavicle']][:3, :3]
    fac = armfac[s][np.linalg.norm(X[armv[s]] - sh, axis=1) > ARMPIT]
    return W, sh, X[v], cKDTree((a + b + c) / 3), a, b, c, n, Cl / np.linalg.norm(Cl, axis=0), fac


def turned(p, sh, axis, ang, fac):
    """The arm's skin after a shoulder turn, each vertex by its own share of it."""
    out = p.copy()
    for f in np.unique(fac):
        k = fac == f; out[k] = (p[k] - sh) @ rotm(axis, ang * f).T + sh
    return out


def put_times(ts):
    global blob
    while len(blob) % 4: blob.append(0)
    o_ = len(blob); d = np.asarray(ts, 'f4').tobytes(); blob += d
    g.bufferViews.append(BufferView(buffer=0, byteOffset=o_, byteLength=len(d)))
    g.accessors.append(Accessor(bufferView=len(g.bufferViews) - 1, componentType=5126, count=len(ts), type='SCALAR',
                                min=[float(ts[0])], max=[float(ts[-1])]))
    return len(g.accessors) - 1


report = {}
angles = np.radians(np.arange(2, MAX + 0.1, 2))
for an in g.animations:
    rot = {ch.target.node: an.samplers[ch.sampler] for ch in an.channels if ch.target.path == 'rotation'}
    for s in 'LR':
        UA, CL, UH = ix[f'Bip01 {s} UpperArm'], ix[f'Bip01 {s} Clavicle'], ix[f'Bip01 {s} UpperArm_h']
        if UA not in rot:
            continue
        # the track resampled at 48 fps first, so each sample's turn goes on its own key (a turn found for one pose
        # and put on a key a few frames off, where the arm is elsewhere, pushed it into the torso there)
        end = float(acc(rot[UA].input)[-1, 0])
        ts = np.unique(np.r_[np.arange(0, end, 1 / 48), end])
        Q = np.array([np.asarray(m.sample(an.name, float(t))[UA][1], float) for t in ts])
        for k in range(1, len(Q)):
            if Q[k] @ Q[k - 1] < 0: Q[k] = -Q[k]
        rvs = np.zeros((len(ts), 3)); before, after = [], []
        for k, t in enumerate(ts):
            W, sh, p, tree, a, b, c, n, Cr, fac = arm_state(an.name, float(t), s)
            dep, nn = depth_at(p, tree, a, b, c, n)
            before.append(float(dep.max()))
            if dep.max() <= CLEAR:
                after.append(float(dep.max())); continue
            deep = dep > CLEAR
            push = (nn[deep] * dep[deep, None]).sum(0); push /= max(np.linalg.norm(push), 1e-9)
            r = (p[deep] * dep[deep, None]).sum(0) / dep[deep].sum() - sh
            axis = np.cross(r, push); axis /= max(np.linalg.norm(axis), 1e-9)
            best = (float(dep.max()), 0.0)
            for ang in angles:
                d2 = float(depth_at(turned(p, sh, axis, ang, fac), tree, a, b, c, n)[0].max())
                if d2 < best[0]: best = (d2, ang)
                if d2 <= CLEAR: break
            after.append(best[0])
            rvs[k] = Cr.T @ (axis * best[1])
        mag = np.linalg.norm(rvs, axis=1)
        if mag.max() > 0:
            sm = taper(ts, rvs, mag)
            # an eased turn on a key that needed none may push the arm in there (the arm has moved on): scaled down
            # until that key is no deeper than it was or CLEAR
            for k in np.where((mag == 0) & (np.linalg.norm(sm, axis=1) > 1e-6))[0]:
                W, sh, p, tree, a, b, c, n, Cr, fac = arm_state(an.name, float(ts[k]), s)
                lim = max(CLEAR, before[k]) + 0.002
                for f in (1.0, 0.66, 0.33, 0.0):
                    v = Cr @ sm[k] * f; ang = np.linalg.norm(v)
                    if ang < 1e-9 or float(depth_at(turned(p, sh, v, ang, fac), tree, a, b, c, n)[0].max()) <= lim:
                        sm[k] = sm[k] * f; break
            for k in range(len(ts)):
                Q[k] = qmul(qrv(sm[k]), Q[k])
            tin = put_times(ts)
            rot[UA].input = tin; rot[UA].output = put(Q)
            if UH in rot:                                 # the twist helper follows with the 0.5 rule
                r_ = np.array(doc['nodes'][UA].get('rotation', [0, 0, 0, 1]), float)
                rot[UH].input = tin; rot[UH].output = put(np.array([qmul(r_, qpow(qmul(qinv(r_), q), 0.5)) for q in Q]))
        report.setdefault(an.name, {})[s] = {'before_cm': round(max(before) * 100, 1), 'after_cm': round(max(after) * 100, 1),
                                             'keys_turned': int((mag > 0).sum()), 'max_turn_deg': round(float(np.degrees(mag.max())), 1)}
    print('ARMTORSO', an.name, report.get(an.name), flush=True)
g.buffers[0].byteLength = len(blob); g.set_binary_blob(bytes(blob)); g.save(dst)
json.dump(report, open(REP, 'w'), indent=1)
