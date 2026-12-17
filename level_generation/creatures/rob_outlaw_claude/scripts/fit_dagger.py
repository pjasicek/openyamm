#!/usr/bin/env python3
"""Place the new dagger (scripts/build_dagger.py, prop_lods.py layout: node Dagger, length along +Y, pommel tip at 0,
guard bar along +X at y 0.114, the blade bending toward +X) where the base's built-in dagger sits on its joint, so the
fists the rebuild solved round the old grips hold it unchanged (mm6_thf_rebuild_claude finish_thf.py).

Old dagger frame, from the body GLB's vertices rigid on the joint (Ybasesword: right hand, Ybasedagger: left), in
the joint's bind frame: the long axis (PCA) pointing to the tip (the end farther from the guard), the guard centre
(vertices more than 22 mm off the axis: the guard and its ball ends) and the guard's width direction (their main
spread across the axis). The new dagger: +Y on the tip direction, its guard centre on the old one, its guard bar
(+X) on the old guard's width direction times SIDE (+1 keeps the bend on that side). Every LOD mesh moves rigidly
(positions and normals).
Usage: fit_dagger.py <body glb> <dagger glb> <out glb> <joint> [side +1|-1]"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

body, src, dst, joint = sys.argv[1:5]
side = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
g = Glb(body)
doc = g.doc
names = [n.get('name') for n in doc['nodes']]
skin = doc['skins'][0]
jl = [names[j] for j in skin['joints']]
ji = jl.index(joint)
ibm = g.accessor(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
pr = doc['meshes'][0]['primitives'][0]
J = g.accessor(pr['attributes']['JOINTS_0'])
W = g.accessor(pr['attributes']['WEIGHTS_0']).astype(float)
v = np.flatnonzero(J[np.arange(len(J)), np.argmax(W, 1)] == ji)
P = g.accessor(pr['attributes']['POSITION']).astype(float)[v]
L = (ibm[ji] @ np.c_[P, np.ones(len(P))].T).T[:, :3]
c = L.mean(0)
ax = np.linalg.svd(L - c)[2][0]
proj = (L - c) @ ax
radial = (L - c) - np.outer(proj, ax)
far = np.linalg.norm(radial, axis=1) > 0.022
guard = L[far].mean(0)
gproj = (guard - c) @ ax
if abs(proj.max() - gproj) < abs(proj.min() - gproj):     # the tip is the end farther from the guard
    ax = -ax
rg = radial[far] - radial[far].mean(0)
wdir = np.linalg.svd(rg)[2][0]
wdir -= (wdir @ ax) * ax
wdir /= np.linalg.norm(wdir)
wdir *= side
R = np.stack([wdir, ax, np.cross(wdir, ax)], 1)               # columns: new X, Y, Z in the joint frame
new_guard = np.array([0.004, 0.114, 0.0])
t = guard - R @ new_guard
print(f'{joint}: old dagger {len(v)} vertices, length {proj.max() - proj.min():.4f}, guard {np.round(guard, 4).tolist()}, '
      f'tip direction {np.round(ax, 3).tolist()}, guard width {np.round(wdir, 3).tolist()}')

d = Glb(src)
for m in d.doc['meshes']:
    for p in m['primitives']:
        a = d.accessor(p['attributes']['POSITION']).astype(float)
        d.set_accessor(p['attributes']['POSITION'], (a @ R.T + t).astype(np.float32))
        if 'NORMAL' in p['attributes']:
            n = d.accessor(p['attributes']['NORMAL']).astype(float) @ R.T
            d.set_accessor(p['attributes']['NORMAL'], (n / np.linalg.norm(n, axis=1, keepdims=True)).astype(np.float32))
d.doc.setdefault('asset', {})['extras'] = {'openyamm_prop_frame': joint, 'fit': 'scripts/fit_dagger.py',
                                           'side': side}
d.save(dst)
json.dump({'joint': joint, 'R': R.tolist(), 't': t.tolist(), 'side': side}, open(dst + '.json', 'w'), indent=1)
print('WROTE', dst)
