#!/usr/bin/env python3
"""Lane L6 grip fixes: record what a solver changed (before GLB -> after GLB) as a fix for l6_grip_apply.py: for each
node whose rotation/translation keys or rest changed, the new keys must be one constant in every clip (the solvers
write constant poses); records "rotations"/"translations" (the constant), "rest" (when the rest changed too) and
"expect" (the before keys' constant, which must also be one constant). Anything else that changed (other channels,
meshes, binds) is reported and makes the recorder fail.
Usage: l6_record_fix.py <before glb> <after glb> <out json> [about text]"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb  # noqa: E402

A, B = Glb(sys.argv[1]), Glb(sys.argv[2])
names = [n.get('name') for n in A.json['nodes']]


def chans(g):
    out = {}
    for an in g.json['animations']:
        for ch in an['channels']:
            out[(an['name'], ch['target']['node'], ch['target']['path'])] = \
                g.accessor(an['samplers'][ch['sampler']]['output']).astype(float)
    return out


ca, cb = chans(A), chans(B)
if set(ca) != set(cb):
    raise SystemExit('the channel sets differ')
changed = {}
for k in ca:
    if ca[k].shape != cb[k].shape or np.abs(ca[k] - cb[k]).max() > 1e-7:
        changed.setdefault((k[1], k[2]), []).append(k[0])
fix = {'about': sys.argv[4] if len(sys.argv) > 4 else '', 'rotations': {}, 'translations': {}, 'rest': [],
       'expect': {'rotations': {}, 'translations': {}}}
for (node, path), clips in sorted(changed.items()):
    n = names[node]
    va = np.concatenate([ca[k] for k in ca if k[1] == node and k[2] == path])
    vb = np.concatenate([cb[k] for k in cb if k[1] == node and k[2] == path])
    if path == 'scale':
        raise SystemExit(f'{n}: scale changed')
    for v, what in ((va, 'before'), (vb, 'after')):
        d = np.abs(v - v[0]).max(1)
        if path == 'rotation':
            d = np.minimum(d, np.abs(v + v[0]).max(1))
        if d.max() > 1e-5:
            raise SystemExit(f'{n} {path}: the {what} keys are not one constant')
    fix['rotations' if path == 'rotation' else 'translations'][n] = vb[0].tolist()
    fix['expect']['rotations' if path == 'rotation' else 'translations'][n] = va[0].tolist()
    ra = A.json['nodes'][node].get(path)
    rb = B.json['nodes'][node].get(path)
    if ra != rb:
        if rb is None or np.abs(np.array(rb) - vb[0]).max() > 1e-5:
            raise SystemExit(f'{n} {path}: the rest changed to something other than the keys')
        if n not in fix['rest']:
            fix['rest'].append(n)
for i, (na, nb) in enumerate(zip(A.json['nodes'], B.json['nodes'])):
    for path in ('rotation', 'translation', 'scale'):
        va_, vb_ = na.get(path), nb.get(path)
        if va_ is not None and vb_ is not None and np.abs(np.array(va_) - np.array(vb_)).max() < 1e-5:
            continue                                     # float noise of a re-written rest
        if va_ != vb_ and (i, path) not in changed:
            raise SystemExit(f'{names[i]} rest {path} changed without its keys')
Path(sys.argv[3]).write_text(json.dumps(fix, indent=1) + '\n')
print('recorded', {k: len(v) for k, v in fix.items() if isinstance(v, (dict, list))}, '->', sys.argv[3])
print('nodes:', sorted(set(list(fix['rotations']) + list(fix['translations']))))
