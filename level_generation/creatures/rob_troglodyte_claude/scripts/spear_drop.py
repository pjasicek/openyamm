#!/usr/bin/env python3
"""The troglodyte lets its spear fall in its death clips. The MM9 death clips were made for an empty hand: with the spear
held, Death, Death2 and Dead plant it upright through the floor (35-64 cm under it, work/spikes/death_sheet.png).

Per death clip, keys on the socket node "Spear" (a joint under Bip02 R Hand, at the clip's own key times):
- held (the socket's rest pose in the hand) until the release (--release, or --lead s before its lowest point first
  comes within --touch of the floor);
- then a fall of --falls seconds in model space: rotation slerped and position lerped from the held pose at the release
  to a resting pose on the floor, with an ease-in (gravity), and lifted where its lowest point would go under the floor;
- the resting pose: the shaft level, rolled so the blade lies flattest, its grip point under the hand's final position
  moved out from the body. Candidates (azimuth --yaw-tries from the shaft's own at the release, push outward in 4 cm
  steps, fall durations --falls) are simulated: the chosen one has the least depth of body points (vertices and
  triangle centroids of both LOD0 primitives, off the right hand and fingers) inside the falling shaft (radius
  --radius, --blade-radius over the blade) over every key of the fall and rest, then the least push and turn.
It lies still to the end of the clip. Dead (the corpse, Death's last pose) holds Death's resting pose.
Usage: spear_drop.py <body glb> <prop glb> <out glb> [--clips Death,Death2] [--dead Dead:Death] [--release Death:0.6]"""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model, matrix_quaternion, slerp, quaternion_matrix  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('glb')
ap.add_argument('prop')
ap.add_argument('out')
ap.add_argument('--clips', default='Death,Death2')
ap.add_argument('--dead', default='Dead:Death')
ap.add_argument('--release', default='', help='release times to try per clip, e.g. Death:0.3/0.4/0.6,Death2:0.433')
ap.add_argument('--touch', type=float, default=0.06)
ap.add_argument('--lead', type=float, default=0.10)
ap.add_argument('--falls', default='0.3,0.4,0.5')
ap.add_argument('--radius', type=float, default=0.028)
ap.add_argument('--blade-radius', type=float, default=0.062)
ap.add_argument('--blade-from', type=float, default=1.25)
ap.add_argument('--rest-y', type=float, default=0.005)
ap.add_argument('--yaw-tries', default='0,20,-20,40,-40,60,-60,90,-90,120,-120,150,-150,180')
o = ap.parse_args()

HAND, SOCKET = 'Bip02 R Hand', 'Spear'
g = Glb(Path(o.glb))
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
hand, sock = names.index(HAND), names.index(SOCKET)
pm = Model(Glb(Path(o.prop)))
prop = np.concatenate([p for p, _ in pm.skinned_positions(pm.world({}))])
prop_h = np.c_[prop, np.ones(len(prop))]
AX = int(np.argmax(prop.max(0) - prop.min(0)))
mid = (prop.max(0) + prop.min(0)) / 2
a0 = mid.copy(); a0[AX] = prop[:, AX].min()
a1 = mid.copy(); a1[AX] = prop[:, AX].max()
LEN = float(a1[AX] - a0[AX])
low_pts = prop[np.random.default_rng(0).choice(len(prop), min(3000, len(prop)), replace=False)]
dom, tri, off = [], [], 0
for pr in m.primitives[:2]:
    dom.append(np.array([m.joints[pr['joints'][v][np.argmax(pr['weights'][v])]] for v in range(len(pr['positions']))]))
    tri.append(pr['triangles'] + off)
    off += len(pr['positions'])
dom = np.concatenate(dom)
tri = np.concatenate(tri)
claw = np.array([' R ' in names[j] and any(k in names[j] for k in ('Hand', 'Finger')) for j in dom])
tri_keep = ~claw[tri].any(1)


def body_points(w):
    X = np.concatenate([p for p, _ in m.skinned_positions(w)[:2]])
    return np.concatenate([X[~claw], X[tri[tri_keep]].mean(1)])


def lowest(W):
    return float((low_pts @ W[:3, :3].T + W[:3, 3])[:, 1].min())


def depth(W, body):
    """deepest body point inside the shaft (m, 0 when clear)"""
    p0 = (W @ np.r_[a0, 1])[:3]
    p1 = (W @ np.r_[a1, 1])[:3]
    d = p1 - p0
    s = np.clip((body - p0) @ d / (d @ d), 0, 1)
    dist = np.linalg.norm(body - (p0 + s[:, None] * d), axis=1)
    r = np.where(s * LEN >= o.blade_from, o.blade_radius, o.radius)
    return float(max(0.0, (r - dist).max()))


def clip_keys(clip):
    anim = g.json['animations'][m.clips[clip]]
    ch = next(c for c in anim['channels'] if c['target']['node'] == hand and c['target']['path'] == 'rotation')
    return g.accessor(anim['samplers'][ch['sampler']]['input'])[:, 0].astype(np.float64)


def level_rotation(d):
    """rotations taking the prop's long axis to the horizontal d, by roll; the flattest first"""
    out = []
    others = [k for k in range(3) if k != AX]
    for roll in np.radians(np.arange(0, 180, 15)):
        u = np.array([0.0, 1.0, 0.0])
        v = np.cross(d, u)
        R = np.zeros((3, 3))
        R[:, AX] = d
        R[:, others[0]] = np.cos(roll) * u + np.sin(roll) * v
        R[:, others[1]] = np.cross(R[:, AX], R[:, others[0]])
        if np.linalg.det(R) < 0:
            R[:, others[1]] *= -1
        pts = prop @ R.T
        out.append((pts[:, 1].max() - pts[:, 1].min(), R))
    out.sort(key=lambda x: x[0])
    return out[0]


def fall(kt, W0, W1, t_rel, t_land):
    """world poses of the spear at the keys after the release"""
    q0 = matrix_quaternion(W0[:3, :3] / np.linalg.norm(W0[:3, :3], axis=0))
    q1 = matrix_quaternion(W1[:3, :3])
    out = []
    for t in kt:
        u = min(1.0, max(0.0, (t - t_rel) / max(t_land - t_rel, 1e-6)))
        s = u * u
        W = np.eye(4)
        W[:3, :3] = quaternion_matrix(slerp(q0, q1, s))
        W[:3, 3] = (1 - s) * W0[:3, 3] + s * W1[:3, 3]
        low = lowest(W)
        if low < o.rest_y:
            W[1, 3] += o.rest_y - low
        out.append(W)
    return out


def write_channels(clip, times, locals_):
    anim = g.json['animations'][m.clips[clip]]
    anim['channels'] = [c for c in anim['channels'] if c['target']['node'] != sock]
    t_acc = g.append_accessor(np.asarray(times)[:, None], 'SCALAR')
    T = np.array([L[:3, 3] for L in locals_])
    Q = np.array([matrix_quaternion(L[:3, :3] / np.linalg.norm(L[:3, :3], axis=0)) for L in locals_])
    for i in range(1, len(Q)):
        if np.dot(Q[i], Q[i - 1]) < 0:
            Q[i] = -Q[i]
    for path, acc in (('translation', g.append_accessor(T, 'VEC3')), ('rotation', g.append_accessor(Q, 'VEC4'))):
        anim['samplers'].append({'input': t_acc, 'output': acc, 'interpolation': 'LINEAR'})
        anim['channels'].append({'sampler': len(anim['samplers']) - 1, 'target': {'node': sock, 'path': path}})


fixed = dict((k, [float(x) for x in v.split('/')]) for k, v in (p.split(':') for p in o.release.split(',') if p))
results = {}
for clip in [c for c in o.clips.split(',') if c]:
    kt = clip_keys(clip)
    poses = [m.world(m.sample(clip, t)) for t in kt]
    bodies = [body_points(w) for w in poses]
    ys = np.array([lowest(w[sock]) for w in poses])
    hit = np.flatnonzero(ys < o.touch)
    t_hit = kt[hit[0]] if len(hit) else kt[-1]
    hand_end = poses[-1][hand][:3, 3].copy()
    away = hand_end - bodies[-1].mean(0)
    away[1] = 0.0
    away /= max(np.linalg.norm(away), 1e-9)
    best = None
    for t_rel in fixed.get(clip, [max(0.0, t_hit - o.lead)]):
      W0 = m.world(m.sample(clip, t_rel))[sock]
      after = [i for i, t in enumerate(kt) if t > t_rel]
      shaft = W0[:3, AX] / np.linalg.norm(W0[:3, AX])
      shaft = np.array([shaft[0], 0.0, shaft[2]])
      shaft = shaft / np.linalg.norm(shaft) if np.linalg.norm(shaft) > 1e-6 else np.array([1.0, 0.0, 0.0])
      for yaw in [float(v) for v in o.yaw_tries.split(',')]:
        c, s = np.cos(np.radians(yaw)), np.sin(np.radians(yaw))
        d = np.array([c * shaft[0] + s * shaft[2], 0.0, -s * shaft[0] + c * shaft[2]])
        span, R = level_rotation(d)
        for push in np.arange(0.0, 0.61, 0.04):
            W1 = np.eye(4)
            W1[:3, :3] = R
            W1[:3, 3] = hand_end + away * push
            W1[1, 3] += o.rest_y - lowest(W1)
            if depth(W1, bodies[-1]) > 0:
                continue
            for fl in [float(v) for v in o.falls.split(',')]:
                t_land = min(kt[-1], t_rel + fl)
                Ws = fall(kt[after], W0, W1, t_rel, t_land)
                worst = max(depth(W, bodies[i]) for W, i in zip(Ws, after))
                cost = (round(worst, 3), push + 0.002 * abs(yaw) + 0.5 * span + 0.2 * abs(fl - 0.4))
                if best is None or cost < best[0]:
                    best = (cost, W1, yaw, push, fl, t_land, span, t_rel, W0)
            break                                      # the first push that clears the body's final pose
    (worst, _), W1, yaw, push, fl, t_land, span, t_rel, W0 = best
    Ws = fall(kt, W0, W1, t_rel, t_land)
    worlds = [w[sock] if t <= t_rel else W for t, w, W in zip(kt, poses, Ws)]
    locals_ = [np.linalg.inv(w[hand]) @ W for w, W in zip(poses, worlds)]
    write_channels(clip, kt, locals_)
    results[clip] = W1
    print(f'{clip}: release {t_rel:.3f} s (would touch at {t_hit:.3f}), fall {fl:.2f} s to {t_land:.3f} s, rest yaw '
          f'{yaw:+.0f}, push {push:.2f} m, blade span {100 * span:.1f} cm, deepest body point in the falling shaft '
          f'{100 * worst:.2f} cm (keys)')

for pair in [p for p in o.dead.split(',') if p]:
    dead, src = pair.split(':')
    kt = clip_keys(dead)
    locals_ = [np.linalg.inv(m.world(m.sample(dead, t))[hand]) @ results[src] for t in kt]
    write_channels(dead, kt, locals_)
    print(f'{dead}: holds {src}\'s resting pose ({len(kt)} keys)')
g.write(Path(o.out))
m2 = Model(Glb(Path(o.out)))
for clip in [c for c in o.clips.split(',') if c] + [p.split(':')[0] for p in o.dead.split(',') if p]:
    dur = max(m2.clip_times(clip))
    low, dep, worst_t = 9.0, 0.0, 0.0
    for t in np.arange(0, dur + 1e-9, 1 / 48):
        w = m2.world(m2.sample(clip, t))
        low = min(low, lowest(w[sock]))
        dd = depth(w[sock], body_points(w))
        if dd > dep:
            dep, worst_t = dd, t
    print(f'CHECK {clip:8s} lowest {100 * low:6.2f} cm, deepest body point in the shaft {100 * dep:5.2f} cm at '
          f'{worst_t:.3f} s (48 fps; off the right claw)')
print('WROTE', o.out)
