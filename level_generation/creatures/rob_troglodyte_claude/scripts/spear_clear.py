#!/usr/bin/env python3
"""Keeps the held spear out of the body and above the floor by turning the right hand at the wrist, per clip, on smoothed
keys (coordinator 2026-12-11: "Clamp the spear tip's 3-4 cm floor dip in [AttackMelee2], with smoothed keys"; the
same pass clears the shaft out of the head, which it crossed in AttackMelee2, Hit2 and Death, and out of the right leg
in Hit and Taunt: scripts/spear_body.py).

The spear is rigid in the hand, so its axis is fixed in the hand's frame. Per key of the clip's Bip02 R Hand rotation
channel: the body (both LOD0 primitives, vertices and triangle centroids, off the right arm) at that key, and the
clearance of the spear = min over body points of (distance to the prop's long axis - r(s)), r = --radius on the shaft
and --blade-radius over the blade, and its lowest point above the floor. Where clearance < --margin or the lowest point
< --floor, the smallest wrist turn that fixes it is searched (axes across the shaft in the hand frame every 15 deg,
angles in 0.25 deg steps). Keys that need a turn form segments; each segment gets the one axis that needs the least
turn over the segment, its angles are spread (running max over --spread s), low-passed (Gaussian --sigma s) and scaled
back up to the need. Other keys and clips are untouched.
Usage: spear_clear.py <body glb> <prop glb> <out glb> --clips AttackMelee2,Hit2,Death:0-0.6 [--margin 0.005]"""
import argparse
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d, maximum_filter1d

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model, quaternion_matrix, matrix_quaternion  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('glb')
ap.add_argument('prop')
ap.add_argument('out')
ap.add_argument('--clips', required=True)
ap.add_argument('--margin', type=float, default=0.005)
ap.add_argument('--floor', type=float, default=0.01)
ap.add_argument('--radius', type=float, default=0.028)
ap.add_argument('--blade-radius', type=float, default=0.062)
ap.add_argument('--blade-from', type=float, default=1.25, help='metres from the butt where the blade starts')
ap.add_argument('--max-deg', type=float, default=25.0)
ap.add_argument('--spread', type=float, default=0.07)
ap.add_argument('--sigma', type=float, default=0.04)
o = ap.parse_args()

HAND, SOCKET = 'Bip02 R Hand', 'Spear'
g = Glb(Path(o.glb))
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
hand, sock = names.index(HAND), names.index(SOCKET)
pm = Model(Glb(Path(o.prop)))
prop = np.concatenate([p for p, _ in pm.skinned_positions(pm.world({}))])
AX = int(np.argmax(prop.max(0) - prop.min(0)))
mid = (prop.max(0) + prop.min(0)) / 2
a0 = mid.copy(); a0[AX] = prop[:, AX].min()
a1 = mid.copy(); a1[AX] = prop[:, AX].max()
LEN = float(a1[AX] - a0[AX])
low_pts = prop[np.random.default_rng(0).choice(len(prop), min(3000, len(prop)), replace=False)]
# body points: LOD0 body and head vertices and triangle centroids, off the right arm
dom, tri, off = [], [], 0
for pr in m.primitives[:2]:
    dom.append(np.array([m.joints[pr['joints'][v][np.argmax(pr['weights'][v])]] for v in range(len(pr['positions']))]))
    tri.append(pr['triangles'] + off)
    off += len(pr['positions'])
dom = np.concatenate(dom)
tri = np.concatenate(tri)
arm = np.array([' R ' in names[j] and any(k in names[j] for k in ('Hand', 'Finger', 'Forearm', 'UpperArm', 'Xhalf'))
                for j in dom])
tri_keep = ~arm[tri].any(1)


def body_points(w):
    X = np.concatenate([p for p, _ in m.skinned_positions(w)[:2]])
    return np.concatenate([X[~arm], X[tri[tri_keep]].mean(1)])


L_sock = None  # the socket's local matrix in the hand (constant: the socket is not animated in these clips)


def spear_world(w_hand_rot, w_hand_pos, Ls):
    W = np.eye(4)
    W[:3, :3] = w_hand_rot
    W[:3, 3] = w_hand_pos
    return W @ Ls


def clearance(W, body):
    p0 = (W @ np.r_[a0, 1])[:3]
    p1 = (W @ np.r_[a1, 1])[:3]
    d = p1 - p0
    s = np.clip((body - p0) @ d / (d @ d), 0, 1)
    dist = np.linalg.norm(body - (p0 + s[:, None] * d), axis=1)
    r = np.where(s * LEN >= o.blade_from, o.blade_radius, o.radius)
    c = float((dist - r).min())
    low = float((low_pts @ W[:3, :3].T + W[:3, 3])[:, 1].min())
    return c, low


def ok(c, low):
    return c >= o.margin and low >= o.floor


def rotvec(axis, deg):
    a = axis / np.linalg.norm(axis)
    th = np.radians(deg)
    k = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(th) * k + (1 - np.cos(th)) * k @ k


total = {}
for spec in o.clips.split(','):
    clip, _, win = spec.partition(':')
    t_lo, t_hi = (float(v) for v in win.split('-')) if win else (0.0, 1e9)
    anim = g.json['animations'][m.clips[clip]]
    ch = next(c for c in anim['channels'] if c['target']['node'] == hand and c['target']['path'] == 'rotation')
    smp = anim['samplers'][ch['sampler']]
    kt = g.accessor(smp['input'])[:, 0].astype(np.float64)
    kq = g.accessor(smp['output']).astype(np.float64)
    frames = []
    for t in kt:
        w = m.world(m.sample(clip, t))
        Rh = w[hand][:3, :3]
        frames.append((w, Rh, w[hand][:3, 3].copy(), np.linalg.inv(w[hand]) @ w[sock], body_points(w)))
    # axes across the shaft, in the hand frame (the shaft direction there is the same at every key)
    u = (frames[0][3][:3, :3] @ np.eye(3)[AX])
    u /= np.linalg.norm(u)
    v1 = np.cross(u, [1.0, 0.0, 0.0]) if abs(u[0]) < 0.9 else np.cross(u, [0.0, 1.0, 0.0])
    v1 /= np.linalg.norm(v1)
    v2 = np.cross(u, v1)
    axes = [np.cos(np.radians(p)) * v1 + np.sin(np.radians(p)) * v2 for p in range(0, 360, 15)]
    degs = np.arange(0.25, o.max_deg + 1e-9, 0.25)

    def need_along(i, axis):
        w, Rh, ph, Ls, body = frames[i]
        c, low = clearance(spear_world(Rh, ph, Ls), body)
        if ok(c, low):
            return 0.0
        for dg in degs:
            if ok(*clearance(spear_world(Rh @ rotvec(axis, dg), ph, Ls), body)):
                return float(dg)
        return np.inf

    active = np.array([t_lo - 1e-6 <= t <= t_hi + 1e-6 for t in kt])
    bad = np.zeros(len(kt), bool)
    for i in range(len(kt)):
        if active[i]:
            c, low = clearance(spear_world(frames[i][1], frames[i][2], frames[i][3]), frames[i][4])
            bad[i] = not ok(c, low)
    theta = np.zeros(len(kt))
    axis_of = np.zeros((len(kt), 3))
    dt = float(np.median(np.diff(kt))) if len(kt) > 1 else 1 / 30
    pad = int(round((o.spread + 3 * o.sigma) / dt))
    seg_id = np.cumsum(np.r_[bad[:1], bad[1:] & ~bad[:-1]]) * bad
    segments = []
    for s in range(1, seg_id.max() + 1):
        idx = np.flatnonzero(seg_id == s)
        segments.append([idx[0], idx[-1]])
    merged = []                                         # segments closer than the smoothing reach become one
    for a, b in segments:
        if merged and a - merged[-1][1] <= 2 * pad:
            merged[-1][1] = b
        else:
            merged.append([a, b])
    for a, b in merged:
        keys = [i for i in range(a, b + 1) if bad[i]]
        best = None
        for axis in axes:
            needs = [need_along(i, axis) for i in keys]
            worst = max(needs)
            if best is None or worst < best[0] - 1e-9 or (abs(worst - best[0]) < 1e-9 and sum(needs) < best[2]):
                best = (worst, axis, sum(needs))
        axis = best[1]
        lo, hi = max(0, a - pad), min(len(kt) - 1, b + pad)
        need = np.zeros(hi - lo + 1)
        for i in range(a, b + 1):
            need[i - lo] = need_along(i, axis) if bad[i] else 0.0
        if not np.isfinite(need).all():
            raise SystemExit(f'{clip}: no turn up to {o.max_deg} deg clears key(s) near {kt[a]:.3f} s')
        spread = maximum_filter1d(need, size=max(1, int(round(o.spread / dt))) * 2 + 1)
        smooth = gaussian_filter1d(spread, sigma=max(o.sigma / dt, 1e-3), mode='constant')
        scale = max(1.0, float(np.max(np.where(need > 0, need / np.maximum(smooth, 1e-9), 0.0))))
        prof = smooth * scale
        # past the window (a let-go) the turn fades out as smoothed: the spear has left the hand, a cut would snap it
        theta[lo:hi + 1] = np.maximum(theta[lo:hi + 1], prof)
        axis_of[lo:hi + 1] = axis
        print(f'{clip}: segment {kt[a]:.3f}-{kt[b]:.3f} s, axis {np.round(axis, 3).tolist()} (hand frame), need max '
              f'{need.max():.2f} deg, applied max {prof.max():.2f} deg over keys {kt[lo]:.3f}-{kt[hi]:.3f} s')
    newq = kq.copy()
    for i in range(len(kt)):
        if theta[i] > 1e-4:
            # local' = local * Rdelta (a turn in the hand's own frame about its origin)
            Rl = quaternion_matrix(kq[i] / np.linalg.norm(kq[i]))
            q = matrix_quaternion(Rl @ rotvec(axis_of[i], theta[i]))
            newq[i] = q if np.dot(q, kq[i]) >= 0 else -q
    acc = g.json['accessors'][smp['output']]
    view = g.json['bufferViews'][acc['bufferView']]
    start = view.get('byteOffset', 0) + acc.get('byteOffset', 0)
    assert acc['componentType'] == 5126 and not view.get('byteStride')
    shared = [k for k, a2 in enumerate(g.json['animations']) for s2 in a2['samplers']
              if s2['output'] == smp['output'] and a2 is not anim]
    assert not shared, f'{clip}: the hand rotation accessor is shared with another clip'
    raw = newq.astype(np.float32).tobytes()
    g.bin[start:start + len(raw)] = raw
    total[clip] = (int(bad.sum()), float(theta.max()), int((theta > 1e-4).sum()), len(kt))
g.write(Path(o.out))
for clip, (nb, mx, nk, n) in total.items():
    print(f'SUMMARY {clip}: {nb} keys needed a turn, max turn {mx:.2f} deg on {nk}/{n} keys')
print('WROTE', o.out)
