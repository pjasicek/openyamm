#!/usr/bin/env python3
"""Inventory of the base MM6 fire elemental (work/base/mm6_fie1.glb) for the N route: the skeleton split into the
figure's bones and the cage/fringe/fx bones (by name), each primitive's material, triangle count and dominant joints,
the materials' extras (uv scroll, blend), the clip durations and which bones each clip animates, and the rest-pose
bounds of the figure versus the cage. Writes work/base/inventory.json.
Usage: base_inventory.py <glb> <out json>"""
import json
import sys
from collections import Counter
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model

g = Glb(Path(sys.argv[1]))
m = Model(g)
d = g.json
names = [n.get('name') for n in d['nodes']]
joints = [names[j] for j in m.joints]
FX = ('Cage', 'Burst', 'Fx', 'Fringe', 'Flame')
fx_bones = [j for j in joints if j.startswith(FX)]
out = {'joints': joints, 'fx_bones': fx_bones, 'figure_bones': [j for j in joints if j not in fx_bones],
       'materials': [{'name': mt.get('name'), 'alpha': mt.get('alphaMode'), 'extras': mt.get('extras'),
                      'extensions': list(mt.get('extensions', {}))} for mt in d['materials']],
       'meshes': [], 'clips': {}}
for mi, mesh in enumerate(d['meshes']):
    prims = []
    for p in mesh['primitives']:
        n_tri = g.json['accessors'][p['indices']]['count'] // 3
        J = g.accessor(p['attributes']['JOINTS_0']).astype(int) if 'JOINTS_0' in p['attributes'] else None
        W = g.accessor(p['attributes']['WEIGHTS_0']) if J is not None else None
        dom = Counter(joints[J[v][np.argmax(W[v])]] for v in range(len(J))).most_common(4) if J is not None else []
        prims.append({'material': d['materials'][p['material']].get('name'), 'triangles': n_tri, 'dominant': dom})
    out['meshes'].append({'name': mesh.get('name'), 'extras': mesh.get('extras'), 'primitives': prims})
for clip, ai in m.clips.items():
    an = d['animations'][ai]
    dur = max(d['accessors'][s['input']]['max'][0] for s in an['samplers'])
    animated = sorted({names[c['target']['node']] for c in an['channels']})
    out['clips'][clip] = {'duration': round(float(dur), 4), 'fx_bones_animated': [b for b in animated if b in fx_bones],
                          'figure_bones_animated': len([b for b in animated if b not in fx_bones])}
posed = m.skinned_positions(m.world({}))
for k, (P, _) in enumerate(posed):
    prim = m.primitives[k]
    out.setdefault('rest_bounds', []).append({'primitive': k, 'min': np.round(P.min(0), 3).tolist(),
                                              'max': np.round(P.max(0), 3).tolist()})
json.dump(out, open(sys.argv[2], 'w'), indent=1)
print(json.dumps({'joints': len(joints), 'fx_bones': fx_bones, 'clips': out['clips'],
                  'meshes': [(x['name'], [(p['material'], p['triangles'], p['dominant'][:2]) for p in x['primitives']])
                             for x in out['meshes']], 'rest_bounds': out['rest_bounds'],
                  'materials': out['materials']}, indent=None)[:6000])
