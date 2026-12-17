"""Layout of an exported GLB for post-processing: meshes and their primitives (material, vertex count, whether any
vertex is weighted to a wing joint), skins, the wing joints' rest TRS and whether rest x inverse bind is identity,
and which channels the clips key on the wing joints. Usage: probe_export.py <glb>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402
from bd_motion_common import rest_world  # noqa: E402

G = Glb(sys.argv[1])
d = G.doc
names = [n.get('name', '') for n in d['nodes']]
wing = {i for i, n in enumerate(names) if n.startswith('Wing_')}
print('extensions', d.get('extensionsUsed'))
for si, s in enumerate(d['skins']):
    print('skin', si, 'joints', len(s['joints']), 'ibm accessor', s['inverseBindMatrices'],
          'wing joint slots', [s['joints'].index(j) for j in sorted(wing) if j in s['joints']])
for ni, n in enumerate(d['nodes']):
    if 'mesh' in n:
        print('node', ni, n.get('name'), 'mesh', n['mesh'], 'skin', n.get('skin'))
for mi, m in enumerate(d['meshes']):
    for pi, p in enumerate(m['primitives']):
        a = p['attributes']
        nv = d['accessors'][a['POSITION']]['count']
        info = ''
        if 'JOINTS_0' in a:
            J = G.accessor(a['JOINTS_0'])
            W = G.accessor(a['WEIGHTS_0']).astype(float)
            if W.max() > 1.5:
                W = W / 255.0 if W.max() <= 255 else W / 65535.0
            skin = d['skins'][0]['joints']
            wj = np.isin(np.array(skin)[J], list(wing))
            ww = (W * wj).sum(1)
            info = f'wing-weighted {int((ww > 0).sum())} full {int((ww > 0.999).sum())}'
        mat = d['materials'][p['material']]['name'] if 'material' in p else '-'
        print(f'mesh {mi} {m.get("name")} prim {pi} {mat} verts {nv} pos acc {a["POSITION"]} {info} '
              f'targets {len(p.get("targets", []))}')
rw = rest_world(d, G)
for si, s in enumerate(d['skins'][:1]):
    ibm = G.accessor(s['inverseBindMatrices']).reshape(-1, 4, 4)
    for k, j in enumerate(s['joints']):
        if j in wing:
            M = rw[j] @ ibm[k].T
            print(names[j], 'parent', [p for p, n in enumerate(d['nodes']) if j in n.get('children', [])],
                  'T', np.round(d['nodes'][j].get('translation', [0, 0, 0]), 4), 'S', d['nodes'][j].get('scale'),
                  'rest*ibm - I', float(np.abs(M - np.eye(4)).max()).__round__(5), 'world pos', rw[j][:3, 3].round(3))
for a in d.get('animations', [])[:2]:
    print('anim', a['name'], sorted({(names[c['target']['node']], c['target']['path']) for c in a['channels']
                                     if c['target']['node'] in wing}))
