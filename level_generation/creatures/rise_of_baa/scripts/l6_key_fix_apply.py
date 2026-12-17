#!/usr/bin/env python3
"""Lane L6 grip fixes: apply re-keyed channels (l6_digit_ease.py's fix JSON) to any build of the same body.
For each clip and joint in "channels": the joint's channel (path) in that clip is re-keyed on the key times of
"input_of"'s channel of the same path in that clip (its sampler input is shared) with "values".
  * Already fixed (the channel's input is input_of's and its values equal "values", 2e-6, quaternion sign free):
    left as it is.
  * Pre-fix (every current key equals expect_values[0], 1e-5): the sampler takes input_of's input and a new output
    accessor (a new sampler if the old one is shared), with input_of's interpolation.
  * Anything else: exit 1, nothing written.
An input already fixed gives the same bytes. Usage: l6_key_fix_apply.py <in glb> <out glb> <fix json>"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb  # noqa: E402

src, dst, fix_path = sys.argv[1:4]
fix = json.loads(Path(fix_path).read_text())
g = Glb(src)
doc = g.json
names = [n.get('name') for n in doc['nodes']]
ni = {n: i for i, n in enumerate(names)}
anims = {an['name']: an for an in doc.get('animations', [])}


def channel(an, node, path):
    for ch in an['channels']:
        if ch['target']['node'] == node and ch['target']['path'] == path:
            return ch
    return None


def same(cur, ref, tol):
    cur = np.asarray(cur, float)
    ref = np.asarray(ref, float)
    if cur.shape != ref.shape:
        return False
    d = np.abs(cur - ref).max(1)
    if cur.shape[1] == 4:
        d = np.minimum(d, np.abs(cur + ref).max(1))
    return bool((d <= tol).all())


plan, bad = [], []
for clip, joints in fix['channels'].items():
    an = anims.get(clip)
    if an is None:
        bad.append(f'no clip {clip}')
        continue
    for jname, spec in joints.items():
        ch = channel(an, ni[jname], spec['path'])
        src_ch = channel(an, ni[spec['input_of']], spec['path'])
        if ch is None or src_ch is None:
            bad.append(f'{clip} {jname}: channel missing')
            continue
        smp = an['samplers'][ch['sampler']]
        src_smp = an['samplers'][src_ch['sampler']]
        cur = g.accessor(smp['output']).astype(float)
        vals = np.asarray(spec['values'], float)
        if smp['input'] == src_smp['input'] and same(cur, vals, 2e-6):
            print(f'  {clip} {jname} {spec["path"]}: already fixed')
            continue
        if same(cur, np.tile(spec['expect_values'][0], (len(cur), 1)), 1e-5):
            plan.append((an, ch, src_smp, vals))
            continue
        bad.append(f'{clip} {jname} {spec["path"]}: keys are neither the pre-fix nor the fixed values')
if bad:
    print('NOT THE EXPECTED BODY, nothing written:\n  ' + '\n  '.join(bad))
    sys.exit(1)
for an, ch, src_smp, vals in plan:
    shared = sum(1 for c in an['channels'] if c['sampler'] == ch['sampler']) > 1
    kind = {3: 'VEC3', 4: 'VEC4'}[vals.shape[1]]
    new = {'input': src_smp['input'], 'output': g.append_accessor(vals, kind),
           'interpolation': src_smp.get('interpolation', 'LINEAR')}
    if shared:
        an['samplers'].append(new)
        ch['sampler'] = len(an['samplers']) - 1
    else:
        an['samplers'][ch['sampler']] = new
    print(f'  {an["name"]} {names[ch["target"]["node"]]} {ch["target"]["path"]}: re-keyed, {len(vals)} keys')
g.write(dst)
print('WROTE', dst)
