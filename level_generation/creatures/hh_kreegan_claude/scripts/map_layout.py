"""Carries the shared Kreegan body layout (made on the Drudge's LOD0) to another export of the same body mesh (the
Trooper: bulked positions, the skin under the armour removed), triangle by triangle.

Both exports come from one Blender mesh with the same old UVs, so a triangle is identified by its primitive and its
three old UV corners; its new corner UVs are taken in the matching corner order. Every triangle must be found.
Usage: map_layout.py <drudge layout npz> <drudge lod0 npz> <target lod0 npz> <out layout npz>"""
import sys

import numpy as np

lay_path, src_path, dst_path, out_path = sys.argv[1:5]
L, S, D = np.load(lay_path), np.load(src_path), np.load(dst_path)


def keys(d):
    old = np.round(d['uv'][d['tri']] * 65536).astype(np.int64)            # (T, 3, 2) old corner UVs
    code = old[..., 0] * 70001 + old[..., 1]                              # one integer per corner
    order = np.argsort(code, axis=1, kind='stable')
    return [(int(p),) + tuple(c) for p, c in zip(d['prim'], np.take_along_axis(code, order, 1))], order


skeys, sorder = keys(S)
lookup = {}
for t, k in enumerate(skeys):
    lookup.setdefault(k, t)
dkeys, dorder = keys(D)
uv = np.zeros((len(dkeys), 3, 2))
missing = 0
for t, k in enumerate(dkeys):
    s = lookup.get(k)
    if s is None:
        missing += 1
        continue
    src_uv = L['uv'][s][sorder[s]]                                        # new UVs in sorted-old-corner order
    uv[t][dorder[t]] = src_uv
if missing:
    raise SystemExit(f'{missing} of {len(dkeys)} triangles have no match')
tri = D['tri']
xyz = np.zeros((len(tri), 3, 3))
np.savez(out_path, uv=uv, tri=tri, xyz=D['pos'][tri] if 'pos' in D.files else xyz, prim=D['prim'])
print('MAP_LAYOUT', len(dkeys), 'triangles mapped')
