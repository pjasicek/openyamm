#!/usr/bin/env python3
"""Per-frame table of an off-hand gate json against support_hand_rob.py's lock windows: phase (lock = inside a window,
ramp = within --ramp s of one, out), offset, angle, radius, depth (back test), sink, finger wraps/gaps, thumb gap, fails.
Usage: support_probe.py <gate json> <support.json> [--clips Attack,AttackThrust,Attack2] [--ramp 0.12]"""
import argparse
import json

ap = argparse.ArgumentParser()
ap.add_argument('gate')
ap.add_argument('support')
ap.add_argument('--clips', default='Attack,AttackThrust,Attack2')
ap.add_argument('--ramp', type=float, default=0.12)
a = ap.parse_args()
g = json.load(open(a.gate))
s = json.load(open(a.support))
for clip in a.clips.split(','):
    win = s['clips'][clip]['windows_s']
    print(f'== {clip} windows {win}')
    for f in g['clips'][clip]['frames']:
        t = f['t']
        ph = 'out'
        for lo, hi in win:
            if lo - 1e-3 <= t <= hi + 1e-3:
                ph = 'LOCK'
            elif ph == 'out' and lo - a.ramp <= t <= hi + a.ramp:
                ph = 'ramp'
        if f.get('no_handle') or f['offset_cm'] > 15:
            continue
        w = ' '.join(f"{k[0]}{f[k]['wrap_deg']:3d}/{f[k]['gap_cm']:.1f}" for k in ('index', 'middle', 'ring', 'little')
                     if k in f)
        print(f"  {t:.3f} {ph:4s} off {f['offset_cm']:5.2f} ang {f['angle_deg']:5.1f} R {f['radius_cm']:.2f} "
              f"depth {f['depth_cm']:+6.2f} sink {f['sink_cm']:.2f} | {w} | th {f['thumb']['gap_cm']:.2f} | "
              f"{','.join(f['fails'])}")
