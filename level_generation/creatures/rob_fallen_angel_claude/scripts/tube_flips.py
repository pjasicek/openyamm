"""Forearm fix: list triangles on the forearm (tube and inner parts) of a body GLB whose face normal points inward
(against the radial direction from the forearm axis), per side, with their t and radius; compares two bodies.
Usage: tube_flips.py <body glb> [<ref body glb>]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402
from forearm_probe import kind_of, side_of  # noqa: E402


def flips(path):
    G = Glb(path)
    doc = G.doc
    names = [n.get('name', '') for n in doc['nodes']]
    skin = doc['skins'][0]
    jn = [names[j] for j in skin['joints']]
    ibm = G.accessor(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
    bind = {jn[k]: np.linalg.inv(ibm[k])[:3, 3] for k in range(len(jn))}
    node = next(n for n in doc['nodes'] if 'mesh' in n and 'skin' in n)
    prim = doc['meshes'][node['mesh']]['primitives'][0]
    P = G.accessor(prim['attributes']['POSITION']).astype(np.float64)
    T = G.accessor(prim['indices']).reshape(-1, 3)
    res = {}
    for side in ('R', 'L'):
        fa = sorted([n for n in jn if side_of(n) == side and kind_of(n) == 'forearm'], key=len)[0]
        hand = sorted([n for n in jn if side_of(n) == side and kind_of(n) == 'hand'], key=len)[0]
        e, w = bind[fa], bind[hand]
        L = np.linalg.norm(w - e)
        ax = (w - e) / L
        c = P[T].mean(1) - e
        t = c @ ax / L
        rv = c - np.outer(c @ ax, ax)
        r = np.linalg.norm(rv, axis=1)
        fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
        area = np.linalg.norm(fn, axis=1)
        cosr = (fn * rv).sum(1) / np.maximum(area * r, 1e-12)
        sel = (t > -0.1) & (t < 1.25) & (r < 0.09) & (area > 1e-8) & (cosr < -0.2)
        res[side] = [(int(k), round(float(t[k]), 3), round(float(r[k]) * 100, 2), round(float(cosr[k]), 2),
                      round(float(area[k]) * 5e3, 3)) for k in np.nonzero(sel)[0]]
    return res


cur = flips(sys.argv[1])
ref = flips(sys.argv[2]) if len(sys.argv) > 2 else None
for side in ('R', 'L'):
    new = cur[side]
    if ref is not None:
        old = {x[0] for x in ref[side]}
        new = [x for x in new if x[0] not in old]
        print(f'SIDE {side}: inward-facing forearm triangles {len(cur[side])} (ref {len(ref[side])}), new ones:')
    else:
        print(f'SIDE {side}: inward-facing forearm triangles {len(new)}:')
    for x in new:
        print('   tri', x[0], 't', x[1], 'r cm', x[2], 'cos', x[3], 'area cm2', x[4])
