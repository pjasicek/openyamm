#!/usr/bin/env python3
"""Crossbowman (lane L6b): find rotation keys whose neighbour has a negative dot product (a sign flip: LINEAR
interpolation then passes near a zero quaternion and the joint spins for one sample), and with --fix rewrite every
rotation sampler sign-continuous. Usage: xb_flips.py <glb> [--fix <out glb>]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import xb_retarget as xr  # noqa: E402

gp = xr.gp
g = gp.Glb(sys.argv[1])
names = [n.get('name') for n in g.json['nodes']]
fix = '--fix' in sys.argv
n_flips = 0
for a in g.json['animations']:
    for ch in a['channels']:
        if ch['target']['path'] != 'rotation':
            continue
        s = a['samplers'][ch['sampler']]
        q = np.array(g.accessor(s['output']), np.float64).reshape(-1, 4)
        d = np.einsum('ij,ij->i', q[1:], q[:-1])
        bad = np.nonzero(d < 0)[0]
        if len(bad):
            n_flips += len(bad)
            t = np.array(g.accessor(g.json['animations'][g.json['animations'].index(a)]['samplers'][ch['sampler']]
                                   ['input'])).ravel()
            print(a['name'], names[ch['target']['node']], 'flips at', np.round(t[bad + 1], 3).tolist()[:6])
            if fix:
                for i in range(1, len(q)):
                    if q[i] @ q[i - 1] < 0:
                        q[i] = -q[i]
                s['output'] = g.append_accessor(q.astype(np.float32), 'VEC4')
print('FLIPS', n_flips)
if fix:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import xb_glbio
    xb_glbio.compact(g)
    g.write(sys.argv[sys.argv.index('--fix') + 1])
    print('WROTE', sys.argv[sys.argv.index('--fix') + 1])
