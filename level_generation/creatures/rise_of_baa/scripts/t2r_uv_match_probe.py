#!/usr/bin/env python3
"""T -> R phase, lane B1: do an export's LOD0 UVs equal the locked layout (work/uv_rob1.npz)? Each triangle of the
export's primitive is matched to the layout triangle with the nearest centroid (bind pose); prints how many match in
UV (centroid within 1 texel at 2K) overall and inside a box.
Usage: t2r_uv_match_probe.py <family> <glb> <mesh name> <primitive> [<xlo> <xhi> <ylo> <yhi>]"""
import json
import struct
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

CREATURES = Path(__file__).resolve().parents[2]
family, path, mesh_name, prim = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
box = [float(v) for v in sys.argv[5:9]] if len(sys.argv) >= 9 else None
raw = open(path, 'rb').read()
n = struct.unpack('<I', raw[12:16])[0]
doc = json.loads(raw[20:20 + n])
binoff = 20 + n + 8
COMP = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}
SIZE = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}


def acc(i):
    a = doc['accessors'][i]
    bv = doc['bufferViews'][a['bufferView']]
    dt = np.dtype(COMP[a['componentType']])
    k = SIZE[a['type']]
    stride = bv.get('byteStride', dt.itemsize * k)
    start = binoff + bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    return np.ndarray((a['count'], k), dt, raw, start, (stride, dt.itemsize)).astype(np.float64)


mesh = next(m for m in doc['meshes'] if m.get('name') == mesh_name)
p = mesh['primitives'][prim]
pos = acc(p['attributes']['POSITION'])
uv = acc(p['attributes']['TEXCOORD_0'])
idx = acc(p['indices']).astype(np.int64).reshape(-1, 3)
ec = pos[idx].mean(1)
euv = uv[idx].mean(1)
lay = np.load(CREATURES / f'rob_{family}_claude' / 'work' / 'uv_rob1.npz')
lc = lay['xyz'].mean(1)
luv = lay['uv'].mean(1)
dist, j = cKDTree(lc).query(ec)
du = np.linalg.norm(euv - luv[j], axis=1) * 2048
ok = (dist < 1e-4) & (du < 1.0)
print('export tris', len(idx), 'centroid matched (<0.1 mm)', int((dist < 1e-4).sum()), 'uv equal (<1 texel)', int(ok.sum()))
if box:
    b = (ec[:, 0] >= box[0]) & (ec[:, 0] <= box[1]) & (ec[:, 1] >= box[2]) & (ec[:, 1] <= box[3])
    print('in box', int(b.sum()), 'matched', int((b & (dist < 1e-4)).sum()), 'uv equal', int((b & ok).sum()),
          'uv offset p50/max texels', round(float(np.median(du[b])), 1), round(float(du[b].max()), 1))
