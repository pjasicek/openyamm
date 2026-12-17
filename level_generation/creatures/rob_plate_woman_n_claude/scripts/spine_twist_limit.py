"""Soft limit of the trunk's axial twist in the swings (playbook: trunk axial twist soft-limited, after
mm6_bar1_claude/scripts/clip_timing.py limit_spine_twist; here on the GLB's keys). The 1Hand SwordAttackR2 swing turns
her shoulders up to 81 deg against her hips at 0.29 s; v4's motion audit counted 14.4 % (C) and 11.0 % (A) of the
spine region's triangles bad there (target 12 % beyond Standing). Per key, each spine joint's rotation from its rest is
split into swing and twist about its own segment axis (the child joint's direction in its frame); the twists' sum T is
kept up to --free deg and squashed beyond, smoothly, toward --max deg (free + span tanh((|T| - free) / span)); each joint
keeps its share. The removed turn is not handed to the neck (in Bip01 the neck carries the clavicles: the shoulders
would turn back with it), so the shoulders, arms and sword turn that much less at the peak of the wind-up.
Args: <in glb> <out glb> [--clips AttackMelee,AttackRanged] [--free 25] [--max 45]
      [--spine 'Bip01 Spine,Bip01 Spine1,Bip01 Spine2,Bip01 Spine3']"""
import argparse, sys
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
import numpy as np
from glb_pose import Glb

ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('dst')
ap.add_argument('--clips', default='AttackMelee,AttackRanged')
ap.add_argument('--free', type=float, default=25.0); ap.add_argument('--max', type=float, default=45.0)
ap.add_argument('--spine', default='Bip01 Spine,Bip01 Spine1,Bip01 Spine2,Bip01 Spine3')
a = ap.parse_args()
g = Glb(a.src); doc = g.json; nodes = doc['nodes']
names = [n.get('name') for n in nodes]; ni = {n: i for i, n in enumerate(names)}
spine = [ni[s] for s in a.spine.split(',')]


def qmul(p, q):
    x1, y1, z1, w1 = p; x2, y2, z2, w2 = q
    return np.array([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
                     w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2])


def qinv(q):
    return np.array([-q[0], -q[1], -q[2], q[3]]) / (q @ q)


def axis_q(axis, ang):
    return np.r_[axis * np.sin(ang / 2), np.cos(ang / 2)]


rest = {j: np.array(nodes[j].get('rotation', [0, 0, 0, 1.0]), float) for j in spine}
axis = {}
for j in spine:
    child = next(c for c in nodes[j]['children'] if names[c].startswith('Bip01') and 'Thigh' not in names[c])
    v = np.array(nodes[child].get('translation', [1.0, 0, 0]), float); axis[j] = v / np.linalg.norm(v)
F, M = np.radians(a.free), np.radians(a.max); span = M - F
for an in doc['animations']:
    if an['name'] not in a.clips.split(','): continue
    ch = {c['target']['node']: c for c in an['channels'] if c['target']['path'] == 'rotation'
          and c['target']['node'] in spine}
    times = [g.accessor(an['samplers'][ch[j]['sampler']]['input']).ravel() for j in spine]
    assert all(len(t) == len(times[0]) and np.allclose(t, times[0]) for t in times), 'spine keys differ in time'
    Q = {j: g.accessor(an['samplers'][ch[j]['sampler']]['output']).astype(float) for j in spine}
    peak_before = peak_after = 0.0
    for k in range(len(times[0])):
        parts = {}
        for j in spine:
            q = Q[j][k] / np.linalg.norm(Q[j][k]); d = qmul(qinv(rest[j]), q)
            tw = 2 * np.arctan2(d[:3] @ axis[j], d[3]); tw = (tw + np.pi) % (2 * np.pi) - np.pi
            parts[j] = (d, tw)
        total = sum(t for _, t in parts.values())
        peak_before = max(peak_before, abs(total))
        if abs(total) <= F:
            peak_after = max(peak_after, abs(total)); continue
        lim = np.copysign(F + span * np.tanh((abs(total) - F) / span), total); s = lim / total
        peak_after = max(peak_after, abs(lim))
        for j in spine:
            d, tw = parts[j]
            swing = qmul(d, axis_q(axis[j], -tw))           # d = swing * twist
            Q[j][k] = qmul(rest[j], qmul(swing, axis_q(axis[j], tw * s)))
    for j in spine:
        out = Q[j].copy()
        for i in range(1, len(out)):
            if out[i] @ out[i - 1] < 0: out[i] = -out[i]
        an['samplers'][ch[j]['sampler']]['output'] = g.append_accessor(out.astype(np.float32), 'VEC4')
    print(f"TWIST {an['name']}: trunk twist peak {np.degrees(peak_before):.0f} -> {np.degrees(peak_after):.0f} deg "
          f"(free {a.free:.0f}, max {a.max:.0f})")
g.write(a.dst); print('WROTE', a.dst)
