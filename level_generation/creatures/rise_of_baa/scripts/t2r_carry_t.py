#!/usr/bin/env python3
"""T -> R phase, lane B1: the R source of a family whose installed T export changed more than colours (grip fixes:
finger and socket rests, skin weights, clips; the ghoul's added Rise clip). Writes the base GLB with, from the T
export:
- JOINTS_0 / WEIGHTS_0 of every mesh primitive (same vertex count required; positions and indices must be equal,
  checked, so the base's layout dump stays valid);
- the rest transforms of every same-named node;
- the animations, all of them, in the T export's order (channels mapped to the base's nodes by name).
Materials, images, variants and everything else stay the base's, so the texpass toolkit (apply.py, l6_add_tiers.py)
sees the base's structure. Check afterwards: clips_unchanged.py <t.glb> <out.glb> must say IDENTICAL.

    t2r_carry_t.py <base.glb> <t.glb> <out.glb>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'rob_prophet_claude' / 'scripts'))
from glb import Glb, COMPONENTS, TYPES  # noqa: E402

base, t = Glb(sys.argv[1]), Glb(sys.argv[2])
bd, td = base.doc, t.doc
assert len(bd['meshes']) == len(td['meshes'])
changed = 0
for mb, mt in zip(bd['meshes'], td['meshes']):
    assert len(mb['primitives']) == len(mt['primitives']), mb.get('name')
    for pb, pt in zip(mb['primitives'], mt['primitives']):
        for key in ('POSITION',):
            assert np.array_equal(base.accessor(pb['attributes'][key]), t.accessor(pt['attributes'][key])), \
                (mb.get('name'), key)
        assert np.array_equal(base.accessor(pb['indices']), t.accessor(pt['indices'])), (mb.get('name'), 'indices')
        for key in ('JOINTS_0', 'WEIGHTS_0'):
            xb = base.accessor(pb['attributes'][key])
            xt = t.accessor(pt['attributes'][key])
            if np.array_equal(xb, xt):
                continue
            ab, at = bd['accessors'][pb['attributes'][key]], td['accessors'][pt['attributes'][key]]
            assert ab['componentType'] == at['componentType'] and ab['type'] == at['type'], key
            # the accessor may be shared (LOD0 colour and shadow copies): give each primitive its own copy
            bd['accessors'].append(dict(ab))
            pb['attributes'][key] = len(bd['accessors']) - 1
            base.set_accessor(pb['attributes'][key], xt)
            changed += 1
print('vertex attributes replaced:', changed)

names = {n.get('name'): i for i, n in enumerate(bd['nodes'])}
rests = 0
for n in td['nodes']:
    i = names.get(n.get('name'))
    assert i is not None, ('node only in T', n.get('name'))
    for k in ('translation', 'rotation', 'scale'):
        if bd['nodes'][i].get(k) != n.get(k):
            if k in n:
                bd['nodes'][i][k] = list(n[k])
            else:
                bd['nodes'][i].pop(k, None)
            rests += 1
print('node rest fields replaced:', rests)


def append(array, acc_type, comp):
    dtype = np.dtype(TYPES[comp])
    array = np.ascontiguousarray(np.asarray(array).astype(dtype)).reshape(len(array), -1)
    bd['bufferViews'].append({'buffer': 0, 'byteLength': array.nbytes})
    vi = len(bd['bufferViews']) - 1
    base.views[vi] = array.tobytes()
    acc = {'bufferView': vi, 'componentType': comp, 'count': int(len(array)), 'type': acc_type}
    if acc_type == 'SCALAR':
        acc['min'] = [float(array.min())]
        acc['max'] = [float(array.max())]
    bd['accessors'].append(acc)
    return len(bd['accessors']) - 1


anims = []
for a in td.get('animations', []):
    samplers, cache = [], {}
    for s in a['samplers']:
        out = dict(s)
        for key in ('input', 'output'):
            src = s[key]
            if src not in cache:
                acc = td['accessors'][src]
                assert acc['type'] in COMPONENTS
                cache[src] = append(t.accessor(src), acc['type'], acc['componentType'])
            out[key] = cache[src]
        samplers.append(out)
    channels = []
    for c in a['channels']:
        tgt = dict(c['target'])
        tgt['node'] = names[td['nodes'][c['target']['node']].get('name')]
        channels.append({**c, 'target': tgt})
    anims.append({**{k: v for k, v in a.items() if k not in ('samplers', 'channels')},
                  'channels': channels, 'samplers': samplers})
bd['animations'] = anims
print('clips:', [a['name'] for a in anims])

# drop the accessors nothing references any more (the base's old clips and replaced weights)
used = set()
for m in bd['meshes']:
    for p in m['primitives']:
        used.update(p['attributes'].values())
        if 'indices' in p:
            used.add(p['indices'])
        for tg in p.get('targets', []):
            used.update(tg.values())
for s in bd.get('skins', []):
    if 'inverseBindMatrices' in s:
        used.add(s['inverseBindMatrices'])
for a in anims:
    for s in a['samplers']:
        used.update((s['input'], s['output']))
remap = {old: new for new, old in enumerate(sorted(used))}
bd['accessors'] = [bd['accessors'][old] for old in sorted(used)]
for m in bd['meshes']:
    for p in m['primitives']:
        p['attributes'] = {k: remap[v] for k, v in p['attributes'].items()}
        if 'indices' in p:
            p['indices'] = remap[p['indices']]
        if 'targets' in p:
            p['targets'] = [{k: remap[v] for k, v in tg.items()} for tg in p['targets']]
for s in bd.get('skins', []):
    if 'inverseBindMatrices' in s:
        s['inverseBindMatrices'] = remap[s['inverseBindMatrices']]
for a in anims:
    for s in a['samplers']:
        s['input'], s['output'] = remap[s['input']], remap[s['output']]
base.save(sys.argv[3])
print('wrote', sys.argv[3])
