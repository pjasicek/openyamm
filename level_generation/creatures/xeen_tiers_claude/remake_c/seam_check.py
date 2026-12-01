#!/usr/bin/env python3
"""Loop seams and key-to-key jumps of the cloth bones (Cape_*) per clip: seam_check.py <glb>"""
import sys
import numpy as np
import scene_lib as sl
m = sl.Model(sys.argv[1])
cape = {i for i, n in enumerate(m.nodes) if n.get('name', '').startswith('Cape_')}
for anim in m.doc['animations']:
    seam = jump = 0.0
    for ch in anim['channels']:
        if ch['target'].get('node') not in cape or ch['target']['path'] != 'rotation':
            continue
        q = m.acc(anim['samplers'][ch['sampler']]['output']).astype(float)
        ang = lambda a, b: np.degrees(2 * np.arccos(np.clip(abs(np.dot(a, b)), 0, 1)))
        seam = max(seam, ang(q[0], q[-1]))
        jump = max(jump, max(ang(q[k], q[k + 1]) for k in range(len(q) - 1)))
    print('%-9s seam %5.1f deg   largest key-to-key turn %5.1f deg' % (anim['name'], seam, jump))
