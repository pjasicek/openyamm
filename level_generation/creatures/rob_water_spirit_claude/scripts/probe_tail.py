"""Tail tip and head probe of the base: rest positions of Tail_20..30, Head, Neck (from the inverse binds), and per tail
joint the LOD0 vertex count, bounds and radius about the joint chain. Usage: probe_tail.py <glb>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'rob_manticore_claude' / 'scripts'))
from glb import Glb  # noqa: E402

G = Glb(sys.argv[1])
gd = G.doc
names = [n.get('name') for n in gd['nodes']]
skin = gd['skins'][0]
joints = [names[j] for j in skin['joints']]
ibm = G.accessor(skin['inverseBindMatrices']).reshape(-1, 4, 4)
wpos = {n: np.linalg.inv(ibm[i].T)[:3, 3] for i, n in enumerate(joints)}
p = gd['meshes'][0]['primitives'][0]
pos = G.accessor(p['attributes']['POSITION'])
J = G.accessor(p['attributes']['JOINTS_0'])
W = G.accessor(p['attributes']['WEIGHTS_0']).astype(float)
if W.max() > 1.5:
    W = W / 255.0
dom = np.array([joints[d] for d in J[np.arange(len(J)), W.argmax(1)]])
for n in (sys.argv[2:] or ['Pelvis', 'Spine1', 'Spine2', 'Neck', 'Head'] + [f'Tail_{k:02d}' for k in range(18, 31)]):
    sel = dom == n
    extra = ''
    if sel.any():
        d = np.linalg.norm(pos[sel] - wpos[n], axis=1)
        extra = f'verts {sel.sum():4d} min {pos[sel].min(0).round(3)} max {pos[sel].max(0).round(3)} r {d.mean():.3f}'
    print(f'{n:8s} at {wpos[n].round(3)} {extra}')
