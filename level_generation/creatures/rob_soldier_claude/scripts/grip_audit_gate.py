#!/usr/bin/env python3
"""Grip audit gate: every clip of the body at 48 fps (every frame, plus the clip's last key) against one Xbase prop.
Usage: grip_audit_gate.py <body glb> <prop glb> <out stem>   -> <out stem>.json (per frame) and <out stem>.txt
Dorsal normal = hand bone local -Z (grip_audit_dorsal.py: curl test on bind and Standing, vertex normals agree)."""
import json
import sys

import numpy as np

from grip_audit_lib import FINGERS, IMPACT, TH, Rig, judge, metrics, severity

DORSAL = np.array([0.0, 0.0, -1.0])
body, prop, stem = sys.argv[1:4]
rig = Rig(body, prop)
res = {'body': body, 'prop': prop, 'thresholds': TH, 'dorsal_local': DORSAL.tolist(), 'clips': {}}
lines = [f'grip audit: {body} + {prop}', 'thresholds: ' + json.dumps(TH), '']
crit = ['a_palm_side', 'b_wrap', 'b_tip', 'c_thumb', 'd_dorsal']
total_fail = {c: 0 for c in crit}
for clip in rig.m.clips:
    frames = []
    for t in rig.times(clip):
        o = metrics(rig, clip, t, DORSAL)
        o = {k: v for k, v in o.items() if not k.startswith('_')}
        o['pass'] = judge(o)
        o['severity'] = severity(o)
        frames.append(o)
    nf = len(frames)
    fails = {c: sum(1 for f in frames if not f['pass'][c]) for c in crit}
    for c in crit:
        total_fail[c] += fails[c]
    w = max(range(nf), key=lambda i: frames[i]['severity'])
    imp = int(round(IMPACT * 48)) if clip in ('Attack', 'AttackThrust') else None
    res['clips'][clip] = {'frames': frames, 'worst': w, 'impact': imp, 'fails': fails}
    W = frames[w]

    def rng(k):
        v = [f[k] for f in frames]
        return f'{min(v):.0f}..{max(v):.0f}'
    lines.append(f'{clip} ({nf} frames) worst frame {w} t={W["t"]:.3f} '
                 + ('ALL PASS' if not any(fails.values()) else 'FAIL frames ' + ' '.join(f'{c}:{n}' for c, n in fails.items() if n)))
    lines.append(f'  axis side {rng("axis_side_mm")} mm (palm skin {W["palm_skin_mm"]:.0f}, dorsal skin '
                 f'{W["dorsal_skin_mm"]:.0f}), channel {rng("channel_mm")} mm, R {W["R_mm"]:.1f} mm, '
                 f'penetration max {max(f["penetration_mm"] for f in frames):.1f} mm')
    lines.append('  wrap min: ' + ' '.join(f'{x} {min(f[x + "_wrap"] for f in frames)}' for x in FINGERS + ('Thumb',))
                 + ' | tip gap max: ' + ' '.join(f'{x} {max(f[x + "_gap_mm"] for f in frames):.1f}' for x in FINGERS + ('Thumb',))
                 + f' | thumb opposite min {min(f["thumb_opposite_deg"] for f in frames):.0f} deg'
                 + f' | thumb into shaft max {max(f["Thumb_pen_mm"] for f in frames):.1f} mm'
                 + f' | dorsal: count max {max(f["dorsal_count"] for f in frames)}, height max '
                 f'{max(f["dorsal_max_mm"] for f in frames):.1f} mm')
    lines.append('  worst: ' + ' '.join(f'{k}={W[k]:.1f}' if isinstance(W[k], float) else f'{k}={W[k]}'
                                        for k in W if k not in ('pass', 't')))
lines.append('')
lines.append('frames failing per criterion (all clips): ' + json.dumps(total_fail))
open(stem + '.json', 'w').write(json.dumps(res, indent=0))
open(stem + '.txt', 'w').write('\n'.join(lines) + '\n')
print('\n'.join(lines))
