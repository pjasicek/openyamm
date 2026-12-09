#!/usr/bin/env python3
"""Freeze and gate a Kore body's UV layout for paint (lane C; from hh_machines2_claude's freeze.py and
gate_layout.py). Run with plain python3 (no Blender):

    python3 level_generation/creatures/kr_shared/freeze_layout.py <project dir> <layout>

1. UV-overlapping painted faces are moved into free texel space (shapely in claude_shared/sparrow_venv tests pairs);
2. writes work/<layout>/paint.glb: the painted faces only, one static primitive, welded normals per bone, the upload
   for the Meshy retexture (enable_original_uv);
3. measures the layout as texture_quality.py does (2048 texels): atlas use, density spread p90/p10, surface on islands
   under 8 triangles, stretch p90; writes work/<layout>/quality.json with PASS against the bars of
   TEXTURE_QUALITY_PASS.md (atlas >= 65 %, spread <= 1.3, fragments <= 3 %, stretch p90 <= 1.5).
A layout with paint.glb is locked: this refuses to run twice (a paid paint may use it).
"""
import json
import struct
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

SHARED = Path(__file__).resolve().parents[1] / 'claude_shared'
sys.path.insert(0, str(SHARED))
from texture_quality import islands, raster_union, weighted_percentile  # noqa: E402

OVERLAP = """
import json, sys, numpy as np, shapely
uv=np.load(sys.argv[1])['uv']
polygons=shapely.polygons(uv)
a,b=shapely.STRtree(polygons).query(polygons,predicate='intersects')
unique=a<b
a,b=a[unique],b[unique]
area=shapely.area(shapely.intersection(polygons[a],polygons[b]))
print(json.dumps([[int(i),int(j),float(s)] for i,j,s in zip(a,b,area) if s>1e-11]))
"""


def intersections(path):
    result = subprocess.run([str(SHARED / 'sparrow_venv/py/bin/python'), '-I', '-c', OVERLAP, str(path)],
                            capture_output=True, text=True, check=True)
    return json.loads(result.stdout)


def relocate(uv, work):
    np.savez_compressed(work / 'primary_check.npz', uv=uv)
    pairs = intersections(work / 'primary_check.npz')
    remaining = [(a, b) for a, b, _ in pairs]
    moved = []
    while remaining:
        hits = np.bincount(np.array(remaining).reshape(-1))
        face = int(np.argmax(hits))
        moved.append(face)
        remaining = [pair for pair in remaining if face not in pair]
    if moved:
        size = 2048
        keep = np.ones(len(uv), bool)
        keep[moved] = False
        occupied = ndimage.binary_dilation(raster_union(uv[keep], size), iterations=4)
        occupied[:3] = occupied[-3:] = True
        occupied[:, :3] = occupied[:, -3:] = True
        for face in moved:
            w, h = np.ceil(np.ptp(uv[face], axis=0) * size).astype(int) + 6
            summed = np.pad(occupied.astype(np.int32).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
            counts = summed[h:, w:] - summed[:-h, w:] - summed[h:, :-w] + summed[:-h, :-w]
            y, x = np.argwhere(counts == 0)[0]
            uv[face] += (np.array([x, y]) + 3) / size - uv[face].min(0)
            occupied[y:y + h, x:x + w] = True
        np.savez_compressed(work / 'primary_check.npz', uv=uv)
        if intersections(work / 'primary_check.npz'):
            raise RuntimeError('corrected layout still overlaps')
    return uv, moved, pairs


def write_paint_glb(path, name, xyz, tri, uv):
    pos = np.stack((xyz[..., 0], xyz[..., 2], -xyz[..., 1]), axis=-1)      # Blender Z up -> glTF Y up
    normals = np.zeros((int(tri.max()) + 1, 3))
    fn = np.cross(pos[:, 1] - pos[:, 0], pos[:, 2] - pos[:, 0])
    for v in range(3):
        np.add.at(normals, tri[:, v], fn)
    normals /= np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 1e-12)
    keys = np.column_stack((tri.ravel(), np.round(uv.reshape(-1, 2), 8)))
    _, first, indices = np.unique(keys, axis=0, return_index=True, return_inverse=True)
    arrays = [pos.reshape(-1, 3)[first].astype('<f4'), normals[tri.ravel()[first]].astype('<f4'),
              uv.reshape(-1, 2)[first].astype('<f4'), indices.reshape(-1).astype('<u4')]
    blob, accessors, views = bytearray(), [], []
    for i, (array, kind) in enumerate(zip(arrays, ['VEC3', 'VEC3', 'VEC2', 'SCALAR'])):
        views.append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': array.nbytes,
                      'target': 34963 if i == 3 else 34962})
        accessors.append({'bufferView': i, 'componentType': 5125 if i == 3 else 5126, 'count': len(array),
                          'type': kind})
        if i == 0:
            accessors[-1].update(min=array.min(0).tolist(), max=array.max(0).tolist())
        blob.extend(array.tobytes())
    doc = {'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'name': name, 'mesh': 0}],
           'meshes': [{'primitives': [{'attributes': {'POSITION': 0, 'NORMAL': 1, 'TEXCOORD_0': 2}, 'indices': 3,
                                       'mode': 4}]}],
           'bufferViews': views, 'accessors': accessors, 'buffers': [{'byteLength': len(blob)}]}
    text = json.dumps(doc, separators=(',', ':')).encode()
    text += b' ' * (-len(text) % 4)
    with path.open('wb') as handle:
        handle.write(struct.pack('<III', 0x46546C67, 2, 28 + len(text) + len(blob)))
        handle.write(struct.pack('<II', len(text), 0x4E4F534A))
        handle.write(text)
        handle.write(struct.pack('<II', len(blob), 0x004E4942))
        handle.write(blob)


def gate(uv, xyz):
    tri_uv, tri_pos = uv.astype(np.float64), xyz.astype(np.float64)
    size = 2048
    extent = float(np.ptp(tri_pos.reshape(-1, 3), 0).max())
    e1, e2 = tri_pos[:, 1] - tri_pos[:, 0], tri_pos[:, 2] - tri_pos[:, 0]
    area3 = 0.5 * np.linalg.norm(np.cross(e1, e2), axis=1)
    px = tri_uv * size
    d1, d2 = px[:, 1] - px[:, 0], px[:, 2] - px[:, 0]
    area2 = 0.5 * np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0])
    ok = area3 > 1e-12
    density = np.sqrt(area2[ok] / area3[ok]) * extent
    w = area3[ok]
    x = e1 / np.maximum(np.linalg.norm(e1, axis=1, keepdims=True), 1e-12)
    y = np.cross(np.cross(e1, e2), x)
    y /= np.maximum(np.linalg.norm(y, axis=1, keepdims=True), 1e-12)
    P = np.stack([np.stack([np.einsum('ij,ij->i', e, x), np.einsum('ij,ij->i', e, y)], 1) for e in (e1, e2)], 2)[ok]
    T = np.stack([d1, d2], 2)[ok]
    sv = np.linalg.svd(T @ np.linalg.pinv(P), compute_uv=False)
    stretch = sv[:, 0] / np.maximum(sv[:, 1], 1e-9)
    union = raster_union(tri_uv)
    isl = islands(tri_uv, tri_pos)
    _, inverse, counts = np.unique(isl, return_inverse=True, return_counts=True)
    fragment = counts[inverse] < 8
    p10, p90 = weighted_percentile(density, w, 10), weighted_percentile(density, w, 90)
    report = {'atlas_pct': round(100 * float(union.mean()), 1), 'spread': round(p90 / p10, 2),
              'islands': int(len(counts)),
              'fragment_surface_pct': round(100 * float(area3[fragment].sum() / area3.sum()), 1),
              'stretch_p90': round(weighted_percentile(stretch, w, 90), 2), 'triangles': int(len(uv)),
              'zero_area_uv': int((area2 < 1e-9).sum())}
    report['pass'] = bool(report['atlas_pct'] >= 65 and report['spread'] <= 1.3
                          and report['fragment_surface_pct'] <= 3 and report['stretch_p90'] <= 1.5
                          and report['zero_area_uv'] == 0)
    return report


def main():
    project, layout = Path(sys.argv[1]).resolve(), sys.argv[2]
    work = project / 'work' / layout
    if (work / 'paint.glb').exists():
        raise SystemExit(f'{layout} is locked (paint.glb exists)')
    full = dict(np.load(work / 'layout.npz'))
    primary = full['primary']
    uv, moved, pairs = relocate(full['uv'][primary].copy(), work)
    if moved:
        full['uv'][primary] = uv
        np.savez_compressed(work / 'layout.npz', **full)
    report = json.loads((work / 'layout.json').read_text())
    report.update(relocated_triangles=moved, original_overlap_pairs=len(pairs))
    (work / 'layout.json').write_text(json.dumps(report, indent=2, default=str) + '\n')
    write_paint_glb(work / 'paint.glb', layout, full['xyz'][primary], full['tri'][primary], uv)
    quality = gate(uv, full['xyz'][primary])
    (work / 'quality.json').write_text(json.dumps(quality, indent=1) + '\n')
    print(layout, 'PASS' if quality['pass'] else 'FAIL', quality, 'relocated', len(moved))


if __name__ == '__main__':
    main()
