"""Base clip probe: duration per clip, and for the finger and arm joints the mean angle (degrees) of each clip's
rotation keys away from the rest rotation, per side. Usage: probe_clips.py <glb>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'rob_manticore_claude' / 'scripts'))
from glb import Glb  # noqa: E402

G = Glb(sys.argv[1])
gd = G.doc
names = [n.get('name') for n in gd['nodes']]


def ang(a, b):
    return np.degrees(2 * np.arccos(np.clip(np.abs((a * b).sum(-1)), 0, 1)))


for anim in gd['animations']:
    dur = max(gd['accessors'][s['input']]['max'][0] for s in anim['samplers'])
    row = {}
    for ch in anim['channels']:
        n = names[ch['target']['node']]
        if ch['target']['path'] != 'rotation':
            continue
        rest = np.array(gd['nodes'][ch['target']['node']].get('rotation', [0, 0, 0, 1]))
        q = G.accessor(anim['samplers'][ch['sampler']]['output'])
        for side in 'LR':
            if n.endswith('_' + side) and any(n.startswith(f) for f in ('Index', 'Middle', 'Ring', 'Pinky', 'Thumb')):
                row.setdefault('fingers_' + side, []).append(ang(q, rest).mean())
            if n in (f'UpperArm_{side}', f'ForeArm_{side}', f'Hand_{side}'):
                row[n] = (ang(q, rest).min(), ang(q, rest).max())
    print(f'{anim["name"]:9s} {dur:5.2f}s', {k: (round(float(np.mean(v)), 1) if isinstance(v, list)
                                                  else tuple(round(float(x)) for x in v)) for k, v in row.items()})
