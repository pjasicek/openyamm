"""Fit LOD1 triangle UVs to the locked B2 atlas after the normal texpass projection.

The three projected corners can lie on one concave chart yet their triangle reaches across a gap
into an unrelated colour. Move only those UVs towards the chart interior, preserving the indexed
positions, weights and normals. The shadow reuses the colour mesh's UVs in triangle order.

Usage: b2_lod1.py <family> <after_far_repair.glb> <output.glb> [--colour-only]
Use --colour-only for split visibility primitives and independently built shadows with different topology.
"""
import itertools
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

colour_only = sys.argv[-1] == '--colour-only'
family, source, output = sys.argv[1:-1] if colour_only else sys.argv[1:]
creatures = Path(__file__).resolve().parents[3]
project = creatures / f'rob_{family}_claude'
sys.path.insert(0, str(creatures / 'claude_shared'))
sys.path.insert(0, str(project / 'scripts'))
from glb import Glb  # noqa: E402
from reduction_uv_audit import Charts  # noqa: E402

# Test edges and interior on a finer barycentric grid than the audit. Try moving each corner independently.
GRID = 24
SAMPLES = np.array([(i, j, GRID - i - j) for i in range(GRID + 1) for j in range(GRID + 1 - i)]) / GRID
MOVES = np.array(list(itertools.product([0, .05, .1, .2, .35, .55, .75, .9, .95, .98], repeat=3)))[:, :, None]


def fit(triangle, anchor, mask):
    """Keep long valid edges where possible. Penalise UV area loss and reject winding reversals."""
    best = None
    loss = np.inf
    for target in [anchor, *triangle]:
        trials = triangle + (target - triangle) * MOVES
        residual = np.sum((trials - triangle) ** 2, axis=(1, 2))
        u, v = trials[:, 1] - trials[:, 0], trials[:, 2] - trials[:, 0]
        signed = u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]
        area = abs(signed)
        score = residual + .3 * np.maximum(0, area[0] - area)
        # A face can project across multiple islands. Its corners may fall outside
        # this chart's cropped mask, including at a negative (wrapping) index.
        bounded = ((trials >= 0) & (trials < mask.shape[::-1])).all(axis=(1, 2))
        selected = np.where(bounded & (score < loss) & (signed * signed[0] >= 0) & (area >= min(1., .04 * area[0])))[0]
        if not len(selected):
            continue
        coords = (SAMPLES @ trials[selected]).astype(int)
        inside = mask[coords[:, :, 1], coords[:, :, 0]].all(axis=1)
        valid = selected[inside]
        if len(valid):
            index = valid[np.argmin(score[valid])]
            best, loss = trials[index], score[index]
    return best


def refit(uv, faces, polygons, size):
    charts = Charts(polygons, size, 1)
    bad, *_ = charts.test(uv, faces, .02)
    corners = uv[faces].astype(float) * size
    for n in np.flatnonzero(bad):
        x, y = corners[n].astype(int).T
        chart = np.bincount(charts.A[y, x]).argmax()
        x0, y0, mask = charts.chart_mask(chart)
        origin = np.array([x0, y0])
        triangle = corners[n] - origin
        centre = triangle.mean(0)
        cx, cy = np.round(centre).astype(int)

        def nearest(region):
            j, i = np.nonzero(region)
            k = np.argmin((i - cx) ** 2 + (j - cy) ** 2)
            return np.array([i[k], j[k]]) + .5

        inside = 0 <= cx < mask.shape[1] and 0 <= cy < mask.shape[0] and mask[cy, cx]
        anchor = centre if inside else nearest(mask)
        fitted = fit(triangle, anchor, mask)
        if fitted is None:
            distance = ndimage.distance_transform_edt(mask)
            interior = distance >= min(6, distance.max())
            fitted = fit(triangle, nearest(interior), mask)
            if fitted is None:
                # Across a long fold, leave room for both ends of a triangle hundreds of texels wide.
                span = np.max(np.ptp(triangle, axis=0))
                interior = distance >= min(max(8, span * .04), distance.max())
                fitted = fit(triangle, nearest(interior), mask)
        if fitted is not None:
            corners[n] = fitted + origin
    return corners / size


model = Glb(source)
meshes = model.doc['meshes']
base = meshes[0]
lod1 = meshes[base['extras']['openyamm_lods'][0]]
shadow = meshes[base['extras']['openyamm_shadow_lods'][1]]


def colour(p):
    pbr = model.doc['materials'][p['material']]['pbrMetallicRoughness']
    return model.doc['textures'][pbr['baseColorTexture']['index']]['source']


def read(p):
    return model.accessor(p['attributes']['TEXCOORD_0']), model.accessor(p['indices']).reshape(-1, 3)


def rebuild(prims, corners):
    p = prims[0]
    uv = read(p)[0]
    faces = np.concatenate([read(part)[1] for part in prims])
    assert len(faces) == len(corners)
    # Split an indexed vertex only where its corners need different UVs. Keep
    # first-use order, including for projects without a texture-pass config.
    vertices = faces.ravel()
    coords = corners.reshape(-1, 2)
    key = np.column_stack((vertices, coords.round(7)))
    _, first, groups = np.unique(key, axis=0, return_index=True, return_inverse=True)
    order = np.argsort(first)
    src, points = vertices[first[order]], coords[first[order]]
    indices = np.argsort(order)[groups.ravel()]
    for name, acc in p['attributes'].items():
        old = model.accessor(acc)
        model.set_accessor(acc, points if name == 'TEXCOORD_0' else old[src])
    offset = 0
    for part in prims:
        count = model.doc['accessors'][part['indices']]['count']
        model.set_accessor(part['indices'], indices[offset:offset+count])
        offset += count
    assert offset == len(indices)
    print('LOD1 vertices', len(uv), '->', len(points))


# Split primitives can share every vertex accessor. Rebuild that buffer once and split its indices back up.
groups = {}
for prim in lod1['primitives']:
    key = tuple(sorted(prim['attributes'].items()))
    groups.setdefault(key, []).append(prim)
protected = {a for mesh in meshes if mesh is not lod1 for p in mesh['primitives'] for a in p['attributes'].values()}
revised = []
for key, prims in groups.items():
    prim = prims[0]
    assert all(colour(p) == colour(prim) for p in prims)
    if colour_only:
        assert protected.isdisjoint(prim['attributes'].values()), 'partially shared attribute buffers'
        protected.update(prim['attributes'].values())
    else:
        assert len(prims) == 1, 'split visibility primitives need --colour-only'
    polygons = [read(p) for p in base['primitives'] if colour(p) == colour(prim)]
    if not polygons:
        raise ValueError('LOD1 uses its own atlas')
    for p in prims:
        revised.append(refit(*read(p), polygons, model.image(colour(p)).size))
    rebuild(prims, np.concatenate(revised[-len(prims):]))
if not colour_only:
    if len(shadow['primitives']) == 1:
        revised = [np.concatenate(revised)]
    for prim, coords in zip(shadow['primitives'], revised, strict=True):
        rebuild([prim], coords)
model.save(output)
