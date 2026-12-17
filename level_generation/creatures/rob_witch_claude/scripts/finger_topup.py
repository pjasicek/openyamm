"""Close the fingers fist_solve_rob.py left open (Witch/Succubus, 2026-12-11: the validated grip gate
rise_of_baa/scripts/grip_audit_gate.py read the index's wrap at 74 deg on the solved wand fist, limit 100; the solver
stops each finger where its first skin touches the thin handle, and a thicker handle made it worse).

On a solved GLB (names mirrored: the holding hand is 'Bip01 R', as fist_solve_rob.py --side R wrote it), at --clip t=0:
the handle axis from the prop reference mesh placed on the socket node (PCA line); per finger (index..little) the
gate's wrap, the net angle its joint chain (root, middle, distal joints and the tip extrapolated 0.8 x the last bone)
turns round the axis, and its sink, the deepest finger skin inside the handle radius --radius. A finger under
--target deg is flexed further about the handle axis at its three joints (shares --share, MCP:PIP:DIP), in 1 deg steps,
until it reaches --target or its sink would pass --max-sink cm. The fist is one constant pose: every clip's rotation keys
of the changed joints and their rest rotations become the new local rotation (as fist_solve_rob.py writes them).
Usage: finger_topup.py <in glb> <prop ref glb> <out glb> --socket Wand --radius 0.0073 [--target 112] [--max-sink 0.5]
       [--share 0.25,0.45,0.30] [--fingers Index,Middle,Ring,Pinky] [--clip Standing]"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model, quaternion_matrix, matrix_quaternion

ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('prop'); ap.add_argument('dst')
ap.add_argument('--socket', required=True); ap.add_argument('--radius', type=float, required=True)
ap.add_argument('--target', type=float, default=112.0); ap.add_argument('--max-sink', type=float, default=0.5)
ap.add_argument('--share', default='0.25,0.45,0.30'); ap.add_argument('--fingers', default='Index,Middle,Ring,Pinky')
ap.add_argument('--clip', default='Standing'); ap.add_argument('--side', default='R')
a = ap.parse_args()
share = np.array([float(v) for v in a.share.split(',')])
g = Glb(Path(a.src)); doc = g.json; m = Model(g)
names = [n.get('name') for n in doc['nodes']]; ni = {n: i for i, n in enumerate(names)}
pg = Glb(Path(a.prop)); pv = np.concatenate([pg.accessor(p['attributes']['POSITION']) for me in pg.json['meshes']
                                             for p in me['primitives']]).astype(float)
pose = m.sample(a.clip, 0.0)
rest_trs = {i: list(m.rest[i]) for i in range(len(m.rest))}


def local_of(i, P):
    return list(P.get(i, rest_trs[i]))


def rotq(axis, ang):
    s = np.sin(ang / 2); return np.array([axis[0] * s, axis[1] * s, axis[2] * s, np.cos(ang / 2)])


def unit(v): return v / np.linalg.norm(v)


jn = [names[j] for j in m.joints]
prims = [p for p in m.primitives if p['skinned']]
dom = [np.array([jn[p['joints'][i][np.argmax(p['weights'][i])]] for i in range(len(p['positions']))]) for p in prims]


def measure(P, finger):
    W = m.world(P)
    S = W[ni[a.socket]]; X = (np.c_[pv, np.ones(len(pv))] @ S.T)[:, :3]
    c = X.mean(0); ax = np.linalg.svd(X - c)[2][0]
    s_fist = (S[:3, 3] - c) @ ax
    e1 = unit(np.cross(ax, [0.0, 1.0, 0.0]) if abs(ax[1]) < 0.9 else np.cross(ax, [1.0, 0.0, 0.0])); e2 = np.cross(ax, e1)
    ch = [W[ni[f'Bip01 {a.side} {finger}{k}']][:3, 3] for k in (1, 2, 3)]
    pts = ch + [ch[2] + 0.8 * (ch[2] - ch[1])]
    ang = [np.arctan2((p - c) @ e2, (p - c) @ e1) for p in pts]
    net = sum((np.diff(np.unwrap(ang))))
    posed = m.skinned_positions(W)
    sink = 0.0
    for (pp, _), d in zip(posed, dom):
        sel = np.array([x.startswith(f'Bip01 {a.side} {finger}') for x in d])
        if not sel.any(): continue
        v = pp[sel] - c; s = v @ ax; r = np.linalg.norm(v - np.outer(s, ax), axis=1)
        on = np.abs(s - s_fist) < 0.06                     # the grip: within 6 cm of the fist centre along the axis
        if on.any(): sink = max(sink, float((a.radius - r[on]).max()))
    return abs(float(np.degrees(net))), sink * 100, ax, c, W


def flexed(P, finger, theta, ax, sign):
    P = dict(P)
    for k, f in zip((1, 2, 3), share):
        j = ni[f'Bip01 {a.side} {finger}{k}']
        W = m.world(P)
        Pw = W[m.parent[j]][:3, :3]; Pw = Pw / np.linalg.norm(Pw, axis=0)
        t, q, s = local_of(j, P)
        Rl = quaternion_matrix(np.asarray(q, float))
        Rn = Pw.T @ quaternion_matrix(rotq(ax, sign * theta * f)) @ Pw @ Rl
        qn = matrix_quaternion(Rn); qn = qn / np.linalg.norm(qn)
        P[j] = [t, qn, s]
    return P


report = {}
changed = {}
for finger in a.fingers.split(','):
    w0, s0, ax, c, W = measure(pose, finger)
    if w0 >= a.target:
        report[finger] = {'wrap': round(w0, 1), 'sink_cm': round(s0, 2), 'added_deg': 0}; continue
    sign = 1.0
    if measure(flexed(pose, finger, np.radians(3), ax, 1.0), finger)[0] < w0: sign = -1.0
    best = (0, w0, s0)
    for deg in range(1, 121):
        P2 = flexed(pose, finger, np.radians(deg), ax, sign)
        w, s, *_ = measure(P2, finger)
        if s > a.max_sink: break
        best = (deg, w, s)
        if w >= a.target: break
    pose = flexed(pose, finger, np.radians(best[0]), ax, sign)
    for k in (1, 2, 3):
        changed[ni[f'Bip01 {a.side} {finger}{k}']] = pose[ni[f'Bip01 {a.side} {finger}{k}']][1]
    report[finger] = {'wrap_before': round(w0, 1), 'wrap': round(best[1], 1), 'sink_cm': round(best[2], 2), 'added_deg': best[0]}
    print('TOPUP', finger, report[finger], flush=True)
# write: constant keys and rest rotations
for j, q in changed.items():
    q = [float(v) for v in q]
    doc['nodes'][j]['rotation'] = q
    for anim in doc['animations']:
        for ch in anim['channels']:
            if ch['target']['node'] == j and ch['target']['path'] == 'rotation':
                smp = anim['samplers'][ch['sampler']]
                n = len(g.accessor(smp['input']))
                smp['output'] = g.append_accessor(np.tile(q, (n, 1)).astype(np.float32), 'VEC4')
g.write(Path(a.dst))
Path(str(a.dst) + '.topup.json').write_text(json.dumps(report, indent=1))
print('TOPUP WROTE', a.dst, report)
