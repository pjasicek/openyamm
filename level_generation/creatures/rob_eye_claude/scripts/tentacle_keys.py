"""Writes the tentacle rotation keys (tentacle_motion.py) into every clip of a spliced Eye GLB, replacing any earlier
tentacle channels. Reports per clip the lowest tentacle joint and the largest turn between keys.
Usage: tentacle_keys.py <in glb> <out glb> [r0=0.055]"""
import os
import re
import sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), 'claude_shared', 'floor'))
from glb import Glb  # noqa: E402
import glb_pose  # noqa: E402
import tentacle_motion as tm  # noqa: E402

src, dst = sys.argv[1:3]
opt = dict(a.split('=', 1) for a in sys.argv[3:])
R0 = float(opt.get('r0', 0.055))
G = Glb(src)
gd = G.doc
names = [n.get('name') for n in gd['nodes']]
model = glb_pose.Model(glb_pose.Glb(src))
tents = {}
for i, n in enumerate(names):
    m = re.fullmatch(r'Tent(\d+)_(\d+)', n or '')
    if m:
        tents.setdefault(int(m.group(1)), {})[int(m.group(2))] = i
chains = [[tents[k][b] for b in sorted(tents[k])] for k in sorted(tents)]
nb = len(chains[0])
radii = [[R0 * (1 - (b + 1) / nb) ** 0.85 + 0.004 for b in range(nb)] for _ in chains]
box01 = names.index('Box01')
tnodes = {i for c in chains for i in c}


def add_accessor(array, ctype, atype):
    gd['bufferViews'].append({'buffer': 0, 'byteLength': 0})
    gd['accessors'].append({'bufferView': len(gd['bufferViews']) - 1, 'componentType': ctype, 'type': atype,
                            'count': 0})
    i = len(gd['accessors']) - 1
    G.set_accessor(i, array)
    return i


for anim in gd['animations']:
    clip = anim['name']
    keep = [c for c in anim['channels'] if c['target']['node'] not in tnodes]
    anim['channels'] = keep
    times, keys = tm.make_keys(model, clip, box01, chains, radii)
    tin = add_accessor(times.astype(np.float32).reshape(-1, 1), 5126, 'SCALAR')
    gd['accessors'][tin]['min'] = [float(times.min())]
    gd['accessors'][tin]['max'] = [float(times.max())]
    worst = 0.0
    for node, q in keys.items():
        q = q / np.linalg.norm(q, axis=1, keepdims=True)
        if len(q) > 1:
            worst = max(worst, float(np.degrees(2 * np.arccos(np.clip(np.abs((q[1:] * q[:-1]).sum(1)), 0, 1))).max()))
        out = add_accessor(q.astype(np.float32), 5126, 'VEC4')
        anim['samplers'].append({'input': tin, 'output': out, 'interpolation': 'LINEAR'})
        anim['channels'].append({'sampler': len(anim['samplers']) - 1, 'target': {'node': node, 'path': 'rotation'}})
    print('CLIP', clip, 'keys', len(times), 'dur', round(float(times[-1]), 3), 'max step deg', round(worst, 1))

# drop samplers no channel uses, then accessors nothing uses
for a in gd['animations']:
    live = sorted({c['sampler'] for c in a['channels']})
    smap = {o: k for k, o in enumerate(live)}
    a['samplers'] = [a['samplers'][i] for i in live]
    for c in a['channels']:
        c['sampler'] = smap[c['sampler']]
used = set()
for m in gd['meshes']:
    for p in m['primitives']:
        used |= set(p['attributes'].values()) | {p['indices']}
for s in gd['skins']:
    used.add(s['inverseBindMatrices'])
for a in gd['animations']:
    for s in a['samplers']:
        used |= {s['input'], s['output']}
order = sorted(used)
amap = {old: new_ for new_, old in enumerate(order)}
gd['accessors'] = [gd['accessors'][i] for i in order]
for m in gd['meshes']:
    for p in m['primitives']:
        p['attributes'] = {k: amap[v] for k, v in p['attributes'].items()}
        p['indices'] = amap[p['indices']]
for s in gd['skins']:
    s['inverseBindMatrices'] = amap[s['inverseBindMatrices']]
for a in gd['animations']:
    for s in a['samplers']:
        s['input'], s['output'] = amap[s['input']], amap[s['output']]
G.save(dst)
print('WROTE', dst)
