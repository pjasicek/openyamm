#!/usr/bin/env python3
"""Lane L6: grip_audit_gate.py's measure (l6_audit_measure.py) per frame at 48 fps for chosen clips, with the sink per
finger: which digit goes into the handle, and when.
Usage: l6_audit_frames.py <body glb> <side> <prop glb> <node> <clip,clip> [--every 1]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from l6_audit_measure import AuditMeasure, LONG  # noqa: E402

body, side, prop, node, clips = sys.argv[1:6]
every = int(sys.argv[sys.argv.index('--every') + 1]) if '--every' in sys.argv else 1
am = AuditMeasure(body, side, prop, node)
for clip in clips.split(','):
    dur = am.m.clip_times(clip)[-1]
    nfr = max(2, int(round(dur * 48)) + 1)
    for k, t in enumerate(np.linspace(0.0, dur, nfr)):
        if k % every:
            continue
        r = am.frame(am.world(clip, float(t)))
        if r.get('no_handle'):
            print(f'{clip} {t:.4f} no handle')
            continue
        sb = ' '.join(f'{f[0]}{v:.2f}' for f, v in r['sink_by'].items())
        wr = ' '.join(f"{f[0]}{r[f]['wrap_deg']}" for f in LONG if f in r)
        print(f"{clip:8s} {t:6.3f} off {r['offset_cm']:4.2f} sink {r['sink_cm']:4.2f} [{sb}] wrap {wr} "
              f"thumb {r['thumb']['gap_cm']}/{r['thumb']['to_fingers_cm']} {','.join(r['fails']) or '-'}", flush=True)
