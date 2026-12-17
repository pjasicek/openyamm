#!/usr/bin/env python3
"""Lane L6: the correction angle per key of an l6_digit_ease.py fix (angle between each value and the pre-fix key).
Usage: l6_ease_angles.py <fix json>"""
import json
import sys

import numpy as np

fix = json.load(open(sys.argv[1]))
for clip, joints in fix['channels'].items():
    for j, spec in joints.items():
        q0 = np.asarray(spec['expect_values'][0], float)
        ang = [float(np.degrees(2 * np.arccos(min(1.0, abs(float(np.dot(q0, v))))))) for v in spec['values']]
        print(f'{clip} {j}: {len(ang)} keys, first {ang[0]:.1f}, last {ang[-1]:.1f}, max {max(ang):.1f} deg; '
              f'largest key-to-key step {max(np.abs(np.diff(ang)), default=0):.1f} deg')
        print('  ', ' '.join(f'{x:.0f}' for x in ang))
