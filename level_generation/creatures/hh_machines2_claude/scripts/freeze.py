"""Freeze a machine layout for paint: move UV-overlapping visible faces into free texel space (copies follow their
twin), write paint.glb (visible faces only, one neutral primitive). -- <layout>"""
from pathlib import Path
import json
import os
import struct
import subprocess
import sys

import numpy as np
from scipy import ndimage

PROJECT = Path(__file__).resolve().parents[1]
SHARED = PROJECT.parent / 'claude_shared'
sys.path.insert(0, str(SHARED))
from texture_quality import raster_union

name = sys.argv[1]
src = dst = PROJECT / 'work' / name
if (dst / 'paint.glb').exists():
    raise SystemExit(f'{name} is locked')
full = dict(np.load(src / 'layout.npz'))
prim = full['primary']
data = {k: (v[prim] if k in ('uv', 'xyz', 'tri') else v) for k, v in full.items()}
uv = data['uv'].copy()


# sparrow's environment supplies GEOS. Test triangle pairs in the same coordinates as the paint upload.
def intersections(path):
    code = """
import json, sys, numpy as np, shapely
uv=np.load(sys.argv[1])['uv']
polygons=shapely.polygons(uv)
a,b=shapely.STRtree(polygons).query(polygons,predicate='intersects')
unique=a<b
a,b=a[unique],b[unique]
area=shapely.area(shapely.intersection(polygons[a],polygons[b]))
print(json.dumps([[int(i),int(j),float(s)] for i,j,s in zip(a,b,area) if s>1e-11]))
"""
    res = subprocess.run(
        [SHARED / 'sparrow_venv/py/bin/python', '-I', '-c', code, path],
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(res.stdout)


np.savez_compressed(dst / 'primary_check.npz', uv=uv)
pairs = intersections(dst / 'primary_check.npz')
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
        shape = np.ptp(uv[face], axis=0)
        w, h = np.ceil(shape * size).astype(int) + 6
        summed = np.pad(occupied.astype(np.int32).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
        counts = summed[h:, w:] - summed[:-h, w:] - summed[h:, :-w] + summed[:-h, :-w]
        y, x = np.argwhere(counts == 0)[0]
        uv[face] += (np.array([x, y]) + 3) / size - uv[face].min(0)
        occupied[y : y + h, x : x + w] = True
np.savez_compressed(dst / 'primary_check.npz', uv=uv)
if intersections(dst / 'primary_check.npz'):
    raise RuntimeError('corrected layout still overlaps')
if moved:
    # Copies of a moved face follow it (same twin UVs before the move).
    old = full['uv'][prim]
    for f in moved:
        delta = uv[f] - old[f]
        same = np.flatnonzero((np.abs(full['uv'].mean(1) - old[f].mean(0)).max(1) < 1e-7) & ~prim)
        full['uv'][same] += delta.mean(0)
    full['uv'][prim] = uv
    np.savez_compressed(dst / 'layout.npz', **full)
report = json.loads((src / 'layout.json').read_text())
report.update(relocated_triangles=moved, original_overlap_pairs=pairs)
(dst / 'layout.json').write_text(json.dumps(report, indent=2) + '\n')

# A single static glTF primitive exposes exactly the locked triangles to the painter, with area-weighted normals
# welded within the same rigid bone (the proxy triangle indices carry that distinction).
xyz = data['xyz']
pos = np.stack((xyz[..., 0], xyz[..., 2], -xyz[..., 1]), axis=-1)
tri = data['tri']
normals = np.zeros((int(tri.max()) + 1, 3))
fn = np.cross(pos[:, 1] - pos[:, 0], pos[:, 2] - pos[:, 0])
for v in range(3):
    np.add.at(normals, tri[:, v], fn)
normals /= np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 1e-12)
keys = np.column_stack((tri.ravel(), np.round(uv.reshape(-1, 2), 8)))
_, first, indices = np.unique(keys, axis=0, return_index=True, return_inverse=True)
arrays = [
    pos.reshape(-1, 3)[first].astype('<f4'),
    normals[tri.ravel()[first]].astype('<f4'),
    uv.reshape(-1, 2)[first].astype('<f4'),
    indices.astype('<u4'),
]
blob = bytearray()
acc = []
views = []
for i, (array, kind) in enumerate(zip(arrays, ['VEC3', 'VEC3', 'VEC2', 'SCALAR'])):
    views.append(
        dict(buffer=0, byteOffset=len(blob), byteLength=array.nbytes, target=34963 if i == 3 else 34962)
    )
    acc.append(dict(bufferView=i, componentType=5125 if i == 3 else 5126, count=len(array), type=kind))
    if i == 0:
        acc[-1].update(min=array.min(0).tolist(), max=array.max(0).tolist())
    blob.extend(array.tobytes())
doc = {
    'asset': {'version': '2.0'},
    'scene': 0,
    'scenes': [{'nodes': [0]}],
    'nodes': [{'name': name, 'mesh': 0}],
    'meshes': [
        {
            'primitives': [
                {'attributes': {'POSITION': 0, 'NORMAL': 1, 'TEXCOORD_0': 2}, 'indices': 3, 'mode': 4}
            ]
        }
    ],
    'bufferViews': views,
    'accessors': acc,
    'buffers': [{'byteLength': len(blob)}],
}
text = json.dumps(doc, separators=(',', ':')).encode()
text += b' ' * (-len(text) % 4)
with (dst / 'paint.glb').open('wb') as f:
    f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(text) + len(blob)))
    f.write(struct.pack('<II', len(text), 0x4E4F534A))
    f.write(text)
    f.write(struct.pack('<II', len(blob), 0x004E4942))
    f.write(blob)
print('locked', name, 'relocated', moved)
