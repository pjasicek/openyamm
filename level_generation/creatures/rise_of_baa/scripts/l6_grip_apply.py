#!/usr/bin/env python3
"""Lane L6 grip fixes: apply a recorded grip fix to a body GLB (any rebuild of the same body: same rig, clips and LODs;
textures may differ). The fix is a JSON of absolute values, so applying it twice gives the same file:

  {"rotations":    {"<node>": [x, y, z, w], ...},   every rotation key of the node, in every clip, becomes this
   "translations": {"<node>": [x, y, z], ...},      every translation key of the node, in every clip, becomes this
   "rest":         ["<node>", ...],                 these nodes' rest rotation/translation take the same values
   "expect":       {"rotations": {...}, "translations": {...}},   the pre-fix values (one constant per node)
   "keys":         {"<clip>": {"<node>": {"rotation"|"translation": [[...], ...]}}},   per-key values (same count)
   "expect_keys":  the same shape: the pre-fix keys
   "rest_values":  {"<node>": {"rotation"|"translation": [...]}},  "expect_rest_values": the pre-fix rest}

Every key of a targeted channel must equal its "expect" value or already its new value (within 2e-3; quaternion sign
free); anything else means the GLB is not the body the fix was made for: exit 1, nothing written. Each written channel
keeps its key times and interpolation; an output accessor shared by other channels is not overwritten (the channel
gets its own sampler). Prints the channels written per node and path.
Usage: l6_grip_apply.py <in glb> <out glb> <fix json>"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb  # noqa: E402

src, out, fix_path = sys.argv[1:4]
fix = json.loads(Path(fix_path).read_text())
g = Glb(src)
doc = g.json
names = [n.get('name') for n in doc['nodes']]
ni = {n: i for i, n in enumerate(names)}
target = {('rotation', n): np.array(v, float) for n, v in fix.get('rotations', {}).items()}
target.update({('translation', n): np.array(v, float) for n, v in fix.get('translations', {}).items()})
expect = {('rotation', n): np.array(v, float) for n, v in fix.get('expect', {}).get('rotations', {}).items()}
expect.update({('translation', n): np.array(v, float) for n, v in fix.get('expect', {}).get('translations', {}).items()})
for (_, n) in target:
    if n not in ni:
        raise SystemExit(f'node {n} not in {src}')


def same(vals, ref, path):
    d = np.abs(vals - ref).max(1)
    if path == 'rotation':
        d = np.minimum(d, np.abs(vals + ref).max(1))
    return bool((d <= 2e-3).all())


def overwrite(acc_index, values):
    acc = doc['accessors'][acc_index]
    view = doc['bufferViews'][acc['bufferView']]
    if acc['componentType'] != 5126 or view.get('byteStride', 0) not in (0, 4 * values.shape[1]):
        raise SystemExit(f'accessor {acc_index} is not tightly packed float32')
    start = view.get('byteOffset', 0) + acc.get('byteOffset', 0)
    data = np.ascontiguousarray(values, np.float32).tobytes()
    g.bin[start:start + len(data)] = data
    acc['min'] = values.astype(np.float32).min(0).tolist()          # float32, as stored (and as append_accessor)
    acc['max'] = values.astype(np.float32).max(0).tolist()


uses = {}
for an in doc.get('animations', []):
    for ch in an['channels']:
        o = an['samplers'][ch['sampler']]['output']
        uses[o] = uses.get(o, 0) + 1
keyfix = {}      # (clip, path, node) -> (target array, expect array): per-key values ("keys" / "expect_keys")
for clip, nodes in fix.get('keys', {}).items():
    for n, paths in nodes.items():
        if n not in ni:
            raise SystemExit(f'node {n} not in {src}')
        for path, v in paths.items():
            ex = fix.get('expect_keys', {}).get(clip, {}).get(n, {}).get(path)
            keyfix[(clip, path, n)] = (np.array(v, float), None if ex is None else np.array(ex, float))
plan = []
bad = []
for an in doc.get('animations', []):
    for ci, ch in enumerate(an['channels']):
        key = (ch['target']['path'], names[ch['target']['node']])
        kf = keyfix.get((an['name'], key[0], key[1]))
        if key not in target and kf is None:
            continue
        smp = an['samplers'][ch['sampler']]
        vals = g.accessor(smp['output']).astype(float)
        if kf is not None:
            tv, ev = kf
            ok = len(tv) == len(vals) and (same(vals, tv, key[0]) or (ev is not None and same(vals, ev, key[0])))
        else:
            tv = np.tile(target[key], (len(vals), 1))
            ok = same(vals, target[key], key[0]) or (key in expect and same(vals, expect[key], key[0]))
        if not ok:
            bad.append(f"{an['name']} {key[1]} {key[0]}: keys {vals.min(0).round(4).tolist()}..{vals.max(0).round(4).tolist()}")
        plan.append((an, ch, smp, key, tv))
for n, paths in fix.get('rest_values', {}).items():
    for path, v in paths.items():
        cur = np.array(doc['nodes'][ni[n]].get(path, [0, 0, 0, 1.0] if path == 'rotation' else [0, 0, 0]), float)
        ex = fix.get('expect_rest_values', {}).get(n, {}).get(path)
        if not (same(cur[None], np.array(v, float), path) or (ex is not None and same(cur[None], np.array(ex, float), path))):
            bad.append(f'{n} rest {path} {cur.round(4).tolist()}')
if bad:
    print('NOT THE EXPECTED BODY, nothing written:\n  ' + '\n  '.join(bad))
    sys.exit(1)
count = {}
for an, ch, smp, key, tv in plan:
    vals = tv
    if uses[smp['output']] == 1:
        overwrite(smp['output'], vals)
    else:
        an['samplers'].append({'input': smp['input'], 'output': g.append_accessor(vals, 'VEC4' if key[0] == 'rotation'
                               else 'VEC3'), 'interpolation': smp.get('interpolation', 'LINEAR')})
        ch['sampler'] = len(an['samplers']) - 1
    count[key] = count.get(key, 0) + 1
for n in fix.get('rest', []):
    for path in ('rotation', 'translation'):
        if (path, n) in target:
            doc['nodes'][ni[n]][path] = [float(x) for x in target[(path, n)]]
            count[(path + ' rest', n)] = 1
for n, paths in fix.get('rest_values', {}).items():
    for path, v in paths.items():
        doc['nodes'][ni[n]][path] = [float(x) for x in v]
        count[(path + ' rest', n)] = 1
missing = [k for k in target if k not in count]
for (path, n), c in sorted(count.items(), key=lambda x: (x[0][1], x[0][0])):
    print(f'  {n:20s} {path:16s} {c} channel(s)' if 'rest' not in path else f'  {n:20s} {path}')
if missing:
    print('  no channel for', missing)
g.write(out)
print('WROTE', out)
