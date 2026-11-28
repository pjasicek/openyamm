#!/usr/bin/env python3
"""Shading normals of a reduced LOD0 taken from the source GLB itself (not from a welded blend).
The installed Cerberus does not shade smooth: its normals sit a median 13 degrees off area-weighted smooth normals
(p90 55), the look the hound project's Blender weld left in the export and that the accepted model shows in game
(LOD1-3 carry it too). Blender's smooth normals on the reduced mesh shade it flatter and cleaner, so the candidate
takes the source's normal interpolated at the closest source surface point whose UV matches the candidate vertex's
(score: 3D distance + UV distance, so the three heads, which share UV texels, and the two lips, which touch, never mix).
A candidate vertex that is a source vertex gets that vertex's normal exactly.
Usage: transfer_normals_glb.py <source.glb> <candidate.glb> <out.glb> [node, default Cerberus]"""
import sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared/floor'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb_pose import Glb  # noqa: E402
from group_weights import closest_on_triangles  # noqa: E402

src, cand, out = (Path(a) for a in sys.argv[1:4])
NODE = sys.argv[4] if len(sys.argv) > 4 else 'Cerberus'


def lod0(g):
    d = g.json; mi = next(n['mesh'] for n in d['nodes'] if n.get('name') == NODE)
    return [(d['materials'][p['material']]['name'], p) for p in d['meshes'][mi]['primitives']]


gs, gc = Glb(src), Glb(cand)
S = {}
for name, p in lod0(gs):
    a = p['attributes']
    S[name] = (gs.accessor(a['POSITION']).astype(np.float64), gs.accessor(a['NORMAL']).astype(np.float64),
               gs.accessor(a['TEXCOORD_0']).astype(np.float64) if 'TEXCOORD_0' in a else None,
               gs.accessor(p['indices']).astype(int).reshape(-1, 3))
UVW = 0.5   # 1 mm of 3D distance weighs like 0.002 of UV (about 4 texels of the 2K atlas)
report = {}
for name, p in lod0(gc):
    sv, sn, suv, sf = S[name]
    a = p['attributes']
    v = gc.accessor(a['POSITION']).astype(np.float64)
    uv = gc.accessor(a['TEXCOORD_0']).astype(np.float64) if 'TEXCOORD_0' in a else None
    tree = cKDTree(sv[sf].mean(1)); k = min(32, len(sf))
    _, near = tree.query(v, k); near = near.reshape(len(v), -1)
    best = np.full(len(v), np.inf); bn = np.zeros((len(v), 3)); bd = np.zeros(len(v))
    for j in range(near.shape[1]):
        tri = sf[near[:, j]]
        bary = closest_on_triangles(v, sv[tri[:, 0]], sv[tri[:, 1]], sv[tri[:, 2]])
        q = (bary[:, :, None] * sv[tri]).sum(1)
        d3 = np.linalg.norm(q - v, axis=1)
        score = d3.copy()
        if uv is not None:
            quv = (bary[:, :, None] * suv[tri]).sum(1)
            score += UVW * np.linalg.norm(quv - uv, axis=1)
        better = score < best
        best[better] = score[better]; bd[better] = d3[better]
        bn[better] = (bary[better, :, None] * sn[tri[better]]).sum(1)
    bn /= np.maximum(np.linalg.norm(bn, axis=1, keepdims=True), 1e-9)
    acc = gc.json['accessors'][a['NORMAL']]; view = gc.json['bufferViews'][acc['bufferView']]
    assert acc['componentType'] == 5126 and view.get('byteStride', 12) == 12
    start = view.get('byteOffset', 0) + acc.get('byteOffset', 0)
    gc.bin[start:start + 12 * len(v)] = bn.astype(np.float32).tobytes()
    report[name] = (len(v), round(float(np.percentile(bd, 99)) * 1000, 2), round(float(bd.max()) * 1000, 2))
gc.write(out)
print('NORMALS', {k: f'{n} vertices, surface distance p99 {p} mm max {m} mm' for k, (n, p, m) in report.items()})
