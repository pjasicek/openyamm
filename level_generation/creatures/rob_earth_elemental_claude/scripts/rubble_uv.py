#!/usr/bin/env python3
"""rob_earth_elemental T2R (lane B3): UVs of the death rubble on the new body layout. The Rubble mesh (and its LODs and
shadow copies) shares the body's material, so after apply.py (which lays out only EarthElemental) its old UVs would
sample the new atlas at random. Each rubble triangle takes the body chart under its centre (apply.py's project_uvs:
nearest LOD0 body triangle facing the same way, each corner the UV of the nearest point of that chart): 68 % of the
rubble's area lies on the body surface in bind pose (scripts/rubble_probe.py), so those parts take the paint of the
body they broke from; the caps (32 %) take the stone of the nearest chart.
Usage: rubble_uv.py <in glb (apply.py output)> <out glb>"""
import sys

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

import apply as AP
from reduction_uv_audit import Charts
import texture_quality as TQ
import tp
from glb import Glb

src, dst = sys.argv[1:3]
layout = np.load(tp.HERE / tp.CFG['layout'])
before = np.load(tp.BEFORE)
g = Glb(src)
doc = g.doc
f0 = before['tri']
chart = TQ.islands(layout['uv'], before['pos'][f0])
mesh = {m['name']: i for i, m in enumerate(doc['meshes'])}
rub = mesh['Rubble']
ex = doc['meshes'][rub].get('extras', {})
lods = [rub] + ex.get('openyamm_lods', [])
shadows = ex.get('openyamm_shadow_lods', [])
size = 2048
body_uv = layout['uv'].reshape(-1, 2)
charts = Charts([(body_uv, np.arange(len(body_uv)).reshape(-1, 3))], (size, size), 2)
clearance = ndimage.distance_transform_edt(charts.cov)[::4, ::4]


def inset_caps(uv):
    """Keep projected cap triangles inside a painted chart, including across concave boundaries."""
    indices = np.arange(uv.size // 2).reshape(-1, 3)
    bad = charts.test(uv.reshape(-1, 2), indices, 0.02)[0]
    if not bad.any():
        return
    # Translate only faces that leave the atlas to the closest patch large enough for them.
    # The 4-pixel grid bounds the nearest-point search. Scale oversized caps uniformly.
    center = uv[bad].mean(axis=1)
    radius = np.linalg.norm(uv[bad] - center[:, None], axis=2).max(axis=1) * size
    target = np.empty_like(center)
    max_radius = int(clearance.max()) - 5
    scale = np.minimum(1, max_radius / np.maximum(radius, 1))
    buckets = np.minimum(np.ceil(radius / 8).astype(int) * 8, max_radius) + 5
    for r in np.unique(buckets):
        hits = np.argwhere(clearance >= r)[:, ::-1] * 4 + 0.5
        sel = buckets == r
        near = cKDTree(hits).query(center[sel] * size)[1]
        target[sel] = hits[near] / size
    uv[bad] = target[:, None] + scale[:, None, None] * (uv[bad] - center[:, None])
    assert not charts.test(uv.reshape(-1, 2), indices, 0.02)[0].any()
    print(f'{bad.sum()} projected rubble triangles moved inside painted charts, {(scale < 1).sum()} scaled')


def rebuild(mi, corner_uv, like=None):
    pr = doc['meshes'][mi]['primitives'][0]
    faces = g.accessor(pr['indices']).reshape(-1, 3).astype(np.int64)
    assert len(faces) == len(corner_uv)
    if like is not None:
        ext = float(np.ptp(like.reshape(-1, 3), 0).max())
        assert np.abs(g.accessor(pr['attributes']['POSITION'])[faces] - like).max() < 0.015 * ext, 'shadow differs'
    srcv, uv, idx = AP.split_vertices(faces, corner_uv)
    for name, acc in pr['attributes'].items():
        data = g.accessor(acc)
        g.set_accessor(acc, uv if name == 'TEXCOORD_0' else data[srcv])
    g.set_accessor(pr['indices'], idx.reshape(-1))
    return len(srcv)


for level, mi in enumerate(lods):
    pr = doc['meshes'][mi]['primitives'][0]
    p1 = g.accessor(pr['attributes']['POSITION']).astype(np.float64)
    f1 = g.accessor(pr['indices']).reshape(-1, 3).astype(np.int64)
    corners = p1[f1]
    uv1, worst = AP.project_uvs(before['pos'], f0, layout['uv'], chart, p1, f1)
    inset_caps(uv1)
    print(f'{doc["meshes"][mi]["name"]}: {len(f1)} tris projected, worst corner distance {worst * 1000:.1f} mm, '
          f'vertices {len(p1)} -> {rebuild(mi, uv1)}')
    if level < len(shadows):
        print(f'  shadow {doc["meshes"][shadows[level]]["name"]} -> {rebuild(shadows[level], uv1, corners)}')
g.save(dst)
print('WROTE', dst)
