#!/usr/bin/env python3
"""Keep the staff's lower shaft out of the gown in the idle clips (fix lane, 2026-12-12: v8's deeper fist put the staff
up to 34 mm into the gown in Fidget and 12 mm in Standing; the orchestrator: under about 15 mm by moving the arm or
wrist out a little in those clips only). Per listed clip, the staff arm's upper arm (Bip01 L UpperArm, her right in
MM9's raw space) is turned at every rotation key, in world space about the shoulder, by a constant angle about the
body's forward axis (+Z) so the arm opens away from the body (abduction). A constant angle per clip: no new motion, the
clips' own sway stays, the fist and its grip are untouched.

Depth measure (also --measure alone): per frame (every 2nd key time), each staff vertex (dominant joint Staff) against
the nearest body vertex not on the staff arm, signed along that vertex's posed normal; the deepest negative distance
within 4 cm, in mm, with the body joint it lies on.
Usage: staff_clear.py <in glb> <out glb|-> [Clip=deg ...] [--measure Clip,Clip]"""
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model, quaternion_matrix, matrix_quaternion  # noqa: E402

argv = sys.argv[1:]
measure = None
if '--measure' in argv:
    k = argv.index('--measure'); measure = argv[k + 1].split(','); del argv[k:k + 2]
src, dst = argv[0], argv[1]
turns = {a.split('=')[0]: float(a.split('=')[1]) for a in argv[2:]}
g = Glb(Path(src)); doc = g.json; m = Model(g)
names = [n.get('name') or '' for n in doc['nodes']]; ni = {n: i for i, n in enumerate(names)}
arm = ni['Bip01 L UpperArm']; par = m.parent[arm]
jn = [names[j] for j in m.joints]
ARM = ('Bip01 L UpperArm', 'Bip01 L Forearm', 'Bip01 L Hand', 'Bip01 L Finger', 'Bip01 L Thumb', 'Bip01 L Index',
       'Bip01 L Middle', 'Bip01 L Ring', 'Bip01 L Pinky', 'Bip01 L ForeTwist', 'Bip01 L UpperArm Twist')
P = [p for p in m.primitives if p['skinned']]
dom = [np.array([jn[p['joints'][i][np.argmax(p['weights'][i])]] for i in range(len(p['positions']))]) for p in P]
is_staff = [d == 'Staff' for d in dom]
is_body = [np.array([not (x == 'Staff' or x.startswith(ARM)) for x in d]) for d in dom]


def depth(world):
    posed = m.skinned_positions(world)
    k = 0
    S, B, N, J = [], [], [], []
    for (pts, tris), p in zip(posed, m.primitives):
        if not p['skinned']:
            continue
        nrm = np.zeros_like(pts)
        a, b, c = (pts[tris[:, i]] for i in range(3))
        fn = np.cross(b - a, c - a)
        for i in range(3):
            np.add.at(nrm, tris[:, i], fn)
        nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
        S.append(pts[is_staff[k]]); B.append(pts[is_body[k]]); N.append(nrm[is_body[k]]); J.append(dom[k][is_body[k]])
        k += 1
    S, B, N, J = np.vstack(S), np.vstack(B), np.vstack(N), np.concatenate(J)
    d, idx = cKDTree(B).query(S)
    s = np.einsum('ij,ij->i', S - B[idx], N[idx])
    bad = (s < 0) & (d < 0.04)
    if not bad.any():
        return 0.0, '-'
    w = np.argmin(np.where(bad, s, 0))
    return -s[w] * 1000, J[idx[w]]


def report(clips):
    for clip in clips:
        times = m.clip_times(clip)[::2]
        best = (0.0, '-', 0.0)
        for t in times:
            dmm, j = depth(m.world(m.sample(clip, t)))
            if dmm > best[0]:
                best = (dmm, j, t)
        print(f'DEPTH {clip:10s} max {best[0]:5.1f} mm on {best[1]} at {best[2]:.2f} s')


if measure:
    report(measure)
if dst == '-':
    raise SystemExit
side = np.sign(m.world({})[arm][0, 3]) or 1.0   # the arm's side of the midline (x)
for clip, deg in turns.items():
    anim = doc['animations'][m.clips[clip]]
    ch = next((c for c in anim['channels'] if c['target']['node'] == arm and c['target']['path'] == 'rotation'), None)
    if ch is None:
        print('CLEAR', clip, 'no upper-arm rotation channel'); continue
    smp = anim['samplers'][ch['sampler']]
    times = g.accessor(smp['input'])[:, 0]; rots = g.accessor(smp['output']).astype(np.float64).copy()
    out = []
    for t, q in zip(times, rots):
        Wd = m.world(m.sample(clip, float(t)))
        Rp = Wd[par][:3, :3] / np.linalg.norm(Wd[par][:3, :3], axis=0)
        k_ = np.array([0.0, 0.0, 1.0])
        # +side about +Z moves a point below the shoulder towards +x*side? pick the sign that moves the elbow outward
        rad = np.radians(deg) * side
        K = np.array([[0, -k_[2], k_[1]], [k_[2], 0, -k_[0]], [-k_[1], k_[0], 0]])
        R = np.eye(3) + np.sin(rad) * K + (1 - np.cos(rad)) * K @ K
        Ra = Rp @ quaternion_matrix(q / np.linalg.norm(q))[:3, :3]
        qn = matrix_quaternion(Rp.T @ R @ Ra); qn /= np.linalg.norm(qn)
        if qn @ q < 0:
            qn = -qn
        out.append(qn)
    smp['output'] = g.append_accessor(np.array(out, np.float32), 'VEC4')
    print('CLEAR', clip, 'keys', len(times), 'deg', deg)
g.write(Path(dst))
print('WROTE', dst)
if measure:
    m = Model(Glb(Path(dst)))
    report(measure)
