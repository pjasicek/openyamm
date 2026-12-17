#!/usr/bin/env python3
"""Spear thrust, step 2: the spear held level at the target. The retargeted RPG spear thrust (donor_attack.py) copies
the donor's hand turns onto our hand, but the donor's spear starts levelled and ours stands upright on the Guard's
Standing grip, so the copied turn leaves ours pointing up. Over a ramp (eased in t0..t1, held to t2, eased out by t3)
the right hand is turned about its own origin (the fist and the spear stay in the hand) by the least rotation taking
the spear axis onto the thrust direction: forward (+Z of the model) pitched down PITCH degrees and turned YAW degrees toward +x (the tip toward the
body's middle from the right hip, the butt outside the right hip). The forearm takes
ROLL_SHARE of that turn's twist about the forearm axis (the hand gives it back), so the wrist does not candy-wrap.
Only the right hand and right forearm rotation keys of the clip change.
Usage: align_spear.py <in glb> <clip> <prop glb (Xbase space)> <out glb> t0 t1 t2 t3 [pitch deg] [roll share]"""
import math
import sys
from pathlib import Path

import numpy as np

CS = Path(__file__).resolve().parents[3] / 'claude_shared'
sys.path.insert(0, str(CS / 'floor'))
import glb_pose as GP  # noqa: E402

IN, CLIP, PROP, OUT = sys.argv[1:5]
T0, T1, T2, T3 = (float(x) for x in sys.argv[5:9])
PITCH = math.radians(float(sys.argv[9]) if len(sys.argv) > 9 else 6.0)
ROLL_SHARE = float(sys.argv[10]) if len(sys.argv) > 10 else 0.6
YAW = math.radians(float(sys.argv[11]) if len(sys.argv) > 11 else 0.0)   # + turns the tip toward +x (the body's left)


def unit(v):
    return v / max(float(np.linalg.norm(v)), 1e-12)


def rot_of(m):
    u, _, vt = np.linalg.svd(np.asarray(m[:3, :3], float))
    q = u @ vt
    if np.linalg.det(q) < 0:
        u[:, -1] *= -1
        q = u @ vt
    return q


def axis_angle(axis, a):
    a_ = unit(np.asarray(axis, float))
    k = np.array([[0, -a_[2], a_[1]], [a_[2], 0, -a_[0]], [-a_[1], a_[0], 0]])
    return np.eye(3) + math.sin(a) * k + (1 - math.cos(a)) * k @ k


def rot_between(u, v):
    u, v = unit(u), unit(v)
    ax = np.cross(u, v)
    s, c = float(np.linalg.norm(ax)), float(np.clip(u @ v, -1, 1))
    return np.eye(3) if s < 1e-9 else axis_angle(ax / s, math.atan2(s, c))


def smooth(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def ramp(t):
    if t < T1:
        return smooth((t - T0) / max(T1 - T0, 1e-6))
    return 1.0 if t <= T2 else 1.0 - smooth((t - T2) / max(T3 - T2, 1e-6))


def twist_about(R, axis):
    q = GP.matrix_quaternion(R)
    p = float(np.dot(q[:3], axis))
    return 2 * math.atan2(p, q[3])


g = GP.Glb(Path(IN))
m = GP.Model(g)
names = [n.get('name') for n in g.json['nodes']]
N = {n: i for i, n in enumerate(names)}
HAND, FORE, XB = N['Bip01 R Hand'], N['Bip01 R Forearm'], N['Xbase']
pm = GP.Model(GP.Glb(Path(PROP)))
V = np.concatenate([p['positions'] for p in pm.primitives])
c = V.mean(0)
AX = np.linalg.svd(V - c)[2][0]
t = (V - c) @ AX
# the tip end is the slimmer, longer end past the grip: the spear head is near the far end of +z in Xbase space
if np.dot(AX, [0, 0, 1]) < 0:
    AX = -AX
anim = g.json['animations'][m.clips[CLIP]]
ch = {(c_['target']['node'], c_['target']['path']): c_ for c_ in anim['channels']}
times = np.array(m.clip_times(CLIP))
DIR = unit(np.array([math.cos(PITCH) * math.sin(YAW), -math.sin(PITCH), math.cos(PITCH) * math.cos(YAW)]))
new_hand, new_fore, report = [], [], []
for tk in times:
    local = m.sample(CLIP, float(tk))
    W = m.world(local)
    w = ramp(float(tk))
    Rh, Rf = rot_of(W[HAND]), rot_of(W[FORE])
    spear = rot_of(W[XB]) @ AX
    full = rot_between(spear, DIR)
    q = GP.matrix_quaternion(full)
    q = q if q[3] >= 0 else -q
    R = GP.quaternion_matrix(GP.slerp(np.array([0.0, 0.0, 0.0, 1.0]), q, w))[:3, :3]
    Rh_new = R @ Rh
    # share the twist about the forearm axis with the forearm (the forearm rolls about its own axis, origin fixed)
    fax = unit(W[HAND, :3, 3] - W[FORE, :3, 3])
    rel = Rh_new @ Rh.T
    tw = twist_about(rel, fax)
    Rf_new = axis_angle(fax, tw * ROLL_SHARE) @ Rf
    Wp_f = W[m.parent[FORE]]
    lf = rot_of(Wp_f).T @ Rf_new
    lh = Rf_new.T @ Rh_new
    new_fore.append(GP.matrix_quaternion(lf))
    new_hand.append(GP.matrix_quaternion(lh))
    after = Rh_new @ Rh.T @ spear
    report.append((float(tk), w, math.degrees(math.acos(float(np.clip(spear @ DIR, -1, 1)))),
                   math.degrees(math.acos(float(np.clip(unit(after) @ DIR, -1, 1)))), math.degrees(tw)))


def put(node, quats):
    q = np.array(quats, float)
    q /= np.linalg.norm(q, axis=1, keepdims=True)
    for i in range(1, len(q)):
        if np.dot(q[i], q[i - 1]) < 0:
            q[i] = -q[i]
    c_ = ch[(node, 'rotation')]
    s = anim['samplers'][c_['sampler']]
    assert len(g.accessor(s['input'])) == len(q), 'rotation keys must be at the clip key times'
    s['output'] = g.append_accessor(q, 'VEC4')


put(HAND, new_hand)
put(FORE, new_fore)
g.write(Path(OUT))
for r in report[::3]:
    print('t %.3f w %.2f spear-to-target %5.1f -> %5.1f deg, twist %6.1f deg' % r)
print('WROTE', OUT)
