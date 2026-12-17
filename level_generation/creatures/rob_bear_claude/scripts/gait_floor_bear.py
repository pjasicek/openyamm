#!/usr/bin/env python3
"""Gait and floor audit of the bear GLB before any binding exists (floor_audit.py, stride_audit.py and gait_gate.py
read installed descriptors). Run with the gltf venv python.

Stride: stride_audit.measure (planted paw vertices' backward speed x clip length) and measure_feet (the paw joints
while low); trusted when they agree within stride_audit.AGREE. Window: the engine plays one loop per stride of travel,
so a clip plays at ground speed / (stride / clip length); gait_audit.WINDOW is the accepted playback range. For the
draft scale it prints the monster speeds (Spd, world units/s) whose wandering (Spd) and chasing (2 x Spd) play inside
the window, and the playback at the speeds asked for (--spd).
Floor (model metres, z up = glTF y): per clip the lowest skinned point per frame (min and max over the clip), the
frames of the walk and run with every paw off the floor (no paw vertex within 1.5 % of the height), and the corpse's
share of vertices within 5 cm of the floor.

    gait_floor_bear.py <glb> --scale 300 [--spd 300 --spd 330]
"""
import argparse
import sys
from pathlib import Path

import numpy as np

CS = Path(__file__).resolve().parents[2] / 'claude_shared'
sys.path.insert(0, str(CS / 'postprocess'))
sys.path.insert(0, str(CS / 'floor'))
import glb_pose  # noqa: E402
import stride_audit  # noqa: E402
import gait_audit  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('glb')
ap.add_argument('--scale', type=float, required=True)
ap.add_argument('--spd', type=float, action='append', default=[])
a = ap.parse_args()
m = glb_pose.Model(glb_pose.Glb(a.glb))
lo, hi = gait_audit.WINDOW
print('WINDOW', lo, hi)
strides = {}
for clip in ('Walking', 'Running'):
    T = m.clip_times(clip)[-1]
    sv, share = stride_audit.measure(m, clip)
    sf = stride_audit.measure_feet(m, clip)
    agree = sv is not None and sf is not None and abs(sv - sf) <= stride_audit.AGREE * max(sv, sf)
    strides[clip] = (sv, T)
    print('STRIDE %-8s %.3f s  vertices %s (contact %.0f%%)  paw joints %s  %s' % (
        clip, T, '%.3f m' % sv if sv is not None else 'unmeasured', 100 * share,
        '%.3f m' % sf if sf is not None else 'none', 'trusted' if agree else 'DISAGREE'))
(ws, wt), (rs, rt) = strides['Walking'], strides['Running']
walk_v, run_v = ws / wt, rs / rt                          # authored speeds, model units/s
spd_walk = (walk_v * lo * a.scale, walk_v * hi * a.scale)
spd_run = (run_v * lo * a.scale / 2, run_v * hi * a.scale / 2)
both = (max(spd_walk[0], spd_run[0]), min(spd_walk[1], spd_run[1]))
print('SPEED authored walk %.3f, run %.3f model units/s; at scale %.1f: wandering fits Spd %.0f-%.0f, chasing '
      '(2 x Spd) fits Spd %.0f-%.0f; both %s' % (walk_v, run_v, a.scale, *spd_walk, *spd_run,
                                                 '%.0f-%.0f' % both if both[0] <= both[1] else 'NONE'))
for spd in a.spd:
    print('PLAYBACK Spd %.0f: walk x%.2f, run x%.2f (window %.2f-%.2f)' % (
        spd, spd / a.scale / walk_v, 2 * spd / a.scale / run_v, lo, hi))
names = [n.get('name') for n in m.glb.json['nodes']]
root = names.index('Spine1')
for clip in m.clips:
    T = m.clip_times(clip)[-1]
    lows, roots, off, near = [], [], 0, 0.0
    times = np.arange(0, T + 1e-6, 1 / 48)
    for t in times:
        W = m.world(m.sample(clip, float(t)))
        posed = m.skinned_positions(W)
        y = np.concatenate([p[:, 1] for p, _ in posed])
        lows.append(y.min())
        roots.append(W[root][1, 3])
        if clip in ('Walking', 'Running') and y.min() > 0.015 * 0.70:
            off += 1
        near = float((y < y.min() + 0.05).mean())
    extra = ''
    if clip in ('Walking', 'Running'):
        extra = '  all paws off %d of %d samples' % (off, len(times))
    if clip in ('Death', 'Dead'):
        extra = '  last frame: %.1f%% of vertices within 5 cm of the lowest' % (100 * near)
    print('FLOOR %-12s lowest %+.4f..%+.4f m  hips %.3f..%.3f%s' % (clip, min(lows), max(lows), min(roots),
                                                                    max(roots), extra))
