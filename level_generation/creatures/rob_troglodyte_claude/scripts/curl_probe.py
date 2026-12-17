#!/usr/bin/env python3
"""Debug for spear_build.py's finger curl: hand-local joint and claw-tip positions of each finger for a few curl
angle sets (the segment axis and sign check). Usage: curl_probe.py <params json>"""
import sys

import numpy as np

sys.argv = ['spear_build.py', '../export/rob_troglodyte.glb', '/dev/null', '/dev/null', sys.argv[1]]
src = open(__file__.replace('curl_probe.py', 'spear_build.py')).read().split("target = P['radius']")[0]
ns = {'__file__': __file__.replace('curl_probe.py', 'spear_build.py'), '__name__': 'probe'}
exec(compile(src, 'spear_build.py', 'exec'), ns)
for f in ns['FINGERS']:
    for a in [(0, 0, 0), (45, 0, 0), (-45, 0, 0), (0, 60, 0), (0, 0, 60), (0, 0, -60)]:
        print(f, a, np.round(ns['finger_points'](f, a) * 1000).astype(int).tolist())
    print('seg axes', {s: np.round(ns['seg_axes'][s], 2).tolist() for s in ns['seg_names'](f)})
