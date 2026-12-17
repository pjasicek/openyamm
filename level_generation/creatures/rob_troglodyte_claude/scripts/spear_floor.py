#!/usr/bin/env python3
"""The held spear against the floor (coordinator 2026-12-11: "Clamp the spear tip's 3-4 cm floor dip in [AttackMelee2],
with smoothed keys"). Every clip at 48 fps: the lowest point of the spear prop (LOD0, placed at the socket node "Spear")
in model space, where y = 0 is the actor's floor.

With --fix CLIP: the clip's Bip02 R Hand rotation keys get an extra rotation about the hand's origin (the wrist) about a
horizontal axis across the shaft, so the spear's lowest point stays at least --margin above the floor. The needed angle
is solved per key (a few Newton steps on the posed prop), spread over neighbouring keys (a running maximum over
--spread seconds), then low-passed (Gaussian, --sigma seconds) and raised back to the need where the low pass fell short;
the fingers ride on the hand, so the grip does not change. Other clips are untouched.
Usage: spear_floor.py <body glb> <prop glb> [--fix AttackMelee2 --out <glb>] [--margin 0.01]"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d, maximum_filter1d

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model, quaternion_matrix  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('glb')
ap.add_argument('prop')
ap.add_argument('--fix', default='')
ap.add_argument('--out', default='')
ap.add_argument('--margin', type=float, default=0.01)
ap.add_argument('--spread', type=float, default=0.06)
ap.add_argument('--sigma', type=float, default=0.04)
ap.add_argument('--fps', type=float, default=48.0)
ap.add_argument('--json', default='')
o = ap.parse_args()

HAND = 'Bip02 R Hand'
SOCKET = 'Spear'
g = Glb(Path(o.glb))
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
hand, sock = names.index(HAND), names.index(SOCKET)
pm = Model(Glb(Path(o.prop)))
prop = np.concatenate([p for p, _ in pm.skinned_positions(pm.world({}))])
prop_h = np.c_[prop, np.ones(len(prop))]


def lowest(world):
    pts = prop_h @ world[sock].T
    return float(pts[:, 1].min())


def scan(clip):
    dur = max(m.clip_times(clip))
    ts = np.arange(0, dur + 1e-9, 1 / o.fps)
    ys = np.array([lowest(m.world(m.sample(clip, t))) for t in ts])
    return ts, ys


report = {}
for clip in m.clips:
    ts, ys = scan(clip)
    report[clip] = {'min_cm': round(100 * ys.min(), 2), 'at_s': round(float(ts[ys.argmin()]), 3),
                    'frames_below_0': int((ys < 0).sum()), 'frames': len(ts)}
    print(f'{clip:14s} lowest {100 * ys.min():7.2f} cm at {ts[ys.argmin()]:.3f} s, frames under the floor '
          f'{(ys < 0).sum()}/{len(ts)}')

if o.fix:
    anim = g.json['animations'][m.clips[o.fix]]
    ch = next(c for c in anim['channels'] if c['target']['node'] == hand and c['target']['path'] == 'rotation')
    smp = anim['samplers'][ch['sampler']]
    kt = g.accessor(smp['input'])[:, 0].astype(np.float64)
    kq = g.accessor(smp['output']).astype(np.float64)

    def pose_with(t, theta, axis_w):
        local = m.sample(o.fix, t)
        w = m.world(local)
        if theta == 0:
            return w, local
        rw = w[hand][:3, :3]
        rw = rw / np.linalg.norm(rw, axis=0)
        a = rw.T @ axis_w
        a /= np.linalg.norm(a)
        dq = np.r_[np.sin(theta / 2) * a, np.cos(theta / 2)]
        q = local[hand][1]
        x1, y1, z1, w1 = q
        x2, y2, z2, w2 = dq
        local[hand][1] = np.array([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
                                   w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2])
        return m.world(local), local

    def lift_axis(w):
        """horizontal axis across the shaft, signed so a positive angle raises the spear's low end"""
        sw = w[sock]
        pts = prop_h @ sw.T
        low = pts[pts[:, 1].argmin(), :3] - w[hand][:3, 3]
        a = np.cross(low, [0.0, 1.0, 0.0])
        a[1] = 0.0
        n = np.linalg.norm(a)
        return a / n if n > 1e-9 else np.array([1.0, 0.0, 0.0])

    need = np.zeros(len(kt))
    axes = np.zeros((len(kt), 3))
    for i, t in enumerate(kt):
        w, _ = pose_with(t, 0.0, None)
        axes[i] = lift_axis(w)
        y0 = lowest(w)
        if y0 >= o.margin:
            continue
        th = 0.0
        for _ in range(8):                                   # secant steps on lowest(theta) = margin
            y = lowest(pose_with(t, th, axes[i])[0])
            if abs(y - o.margin) < 2e-4:
                break
            d = (lowest(pose_with(t, th + 0.01, axes[i])[0]) - y) / 0.01
            if abs(d) < 1e-6:
                break
            th += (o.margin - y) / d
        need[i] = th
    dt = float(np.median(np.diff(kt))) if len(kt) > 1 else 1 / 30
    spread = maximum_filter1d(need, size=max(1, int(round(o.spread / dt)) * 2 + 1))
    smooth = gaussian_filter1d(spread, sigma=max(o.sigma / dt, 1e-3), mode='nearest')
    scale = np.max(np.where(need > 1e-6, need / np.maximum(smooth, 1e-9), 0.0)) if (need > 0).any() else 1.0
    theta = smooth * max(1.0, scale)
    # one axis for the whole correction: the need-weighted mean (so the low pass does not blend opposing axes)
    axis = (axes * need[:, None]).sum(0)
    axis = axis / np.linalg.norm(axis) if np.linalg.norm(axis) > 0 else np.array([1.0, 0.0, 0.0])
    newq = kq.copy()
    for i, t in enumerate(kt):
        if theta[i] <= 1e-6:
            continue
        _, local = pose_with(t, theta[i], axis)
        q = local[hand][1]
        newq[i] = q if np.dot(q, kq[i]) >= 0 else -q
    print(f'FIX {o.fix}: {len(kt)} keys, {(need > 0).sum()} need a lift, max need {np.degrees(need.max()):.2f} deg, '
          f'applied max {np.degrees(theta.max()):.2f} deg over {(theta > 1e-4).sum()} keys, axis {axis.round(3).tolist()}')
    acc = g.json['accessors'][smp['output']]
    view = g.json['bufferViews'][acc['bufferView']]
    start = view.get('byteOffset', 0) + acc.get('byteOffset', 0)
    assert acc['componentType'] == 5126 and not view.get('byteStride')
    raw = newq.astype(np.float32).tobytes()
    g.bin[start:start + len(raw)] = raw
    g.write(Path(o.out))
    m = Model(Glb(Path(o.out)))
    ts, ys = scan(o.fix)
    report[o.fix + '_fixed'] = {'min_cm': round(100 * ys.min(), 2), 'frames_below_0': int((ys < 0).sum()),
                                'max_need_deg': round(float(np.degrees(need.max())), 2),
                                'applied_max_deg': round(float(np.degrees(theta.max())), 2),
                                'keys_changed': int((theta > 1e-4).sum()), 'keys': len(kt)}
    print(f'AFTER {o.fix}: lowest {100 * ys.min():.2f} cm, frames under the floor {(ys < 0).sum()}/{len(ts)} -> {o.out}')
if o.json:
    Path(o.json).write_text(json.dumps(report, indent=1))
