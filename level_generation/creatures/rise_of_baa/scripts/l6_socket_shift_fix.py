#!/usr/bin/env python3
"""Lane L6 grip fixes: write a recorded fix (for l6_grip_apply.py) that moves a socket node's translation by a fixed
vector in its parent's frame (hand-local metres): every translation key in every clip and the rest take the pre-fix
value plus the shift. The socket's translation keys must be one constant across all clips (the pre-fix value,
recorded as "expect").
Usage: l6_socket_shift_fix.py <body glb> <socket node> <dx,dy,dz> <out json> [about text]"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb  # noqa: E402

g = Glb(sys.argv[1])
node, shift, out = sys.argv[2], np.array([float(x) for x in sys.argv[3].split(',')]), sys.argv[4]
names = [n.get('name') for n in g.json['nodes']]
ni = names.index(node)
keys = []
for an in g.json['animations']:
    for ch in an['channels']:
        if ch['target']['node'] == ni and ch['target']['path'] == 'translation':
            keys.append(g.accessor(an['samplers'][ch['sampler']]['output']).astype(float))
allk = np.concatenate(keys)
if np.abs(allk - allk[0]).max() > 1e-6:
    raise SystemExit(f'{node} translation keys are not constant: {allk.min(0)}..{allk.max(0)}')
t0 = allk[0]
rest = np.array(g.json['nodes'][ni].get('translation', [0, 0, 0]), float)
print(node, 'keys', t0.tolist(), 'in', len(keys), 'channels; rest', rest.tolist(), 'shift', shift.tolist())
fix = {'about': sys.argv[5] if len(sys.argv) > 5 else '',
       'translations': {node: (t0 + shift).tolist()},
       'rest': [node],
       'expect': {'translations': {node: t0.tolist()}},
       'rest_before': {node: rest.tolist()}}
Path(out).write_text(json.dumps(fix, indent=2) + '\n')
print('WROTE', out, 'new', (t0 + shift).tolist())
