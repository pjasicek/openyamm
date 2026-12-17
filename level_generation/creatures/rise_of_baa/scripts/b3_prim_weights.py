#!/usr/bin/env python3
"""Lane B3: per primitive of the first meshes of a GLB: vertex count, weight sums (share under 0.5), the joints the
weights use most, and the bind-pose y range, to find a primitive whose skinning collapses (a head that vanishes).
Usage: b3_prim_weights.py <glb> [meshes, default 2]"""
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared'))
import region_variants as RV  # noqa: E402

doc, binary = RV.read_glb(sys.argv[1])
NT = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}


def acc(i):
    a = doc['accessors'][i]
    bv = doc['bufferViews'][a['bufferView']]
    n = NT[a['type']]
    dt = np.dtype(CT[a['componentType']])
    stride = bv.get('byteStride', n * dt.itemsize)
    off = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    out = np.empty((a['count'], n), dt)
    for k in range(a['count']):
        out[k] = np.frombuffer(binary, dt, n, off + k * stride)
    if a.get('normalized'):
        out = out.astype(np.float64) / np.iinfo(dt).max
    return out


for m in doc['meshes'][:int(sys.argv[2]) if len(sys.argv) > 2 else 2]:
    for pi, p in enumerate(m['primitives']):
        at = p['attributes']
        pos = acc(at['POSITION'])
        w = acc(at['WEIGHTS_0']).astype(np.float64)
        j = acc(at['JOINTS_0'])
        top = np.bincount(j[w > 0.3].ravel(), minlength=1).argsort()[::-1][:4]
        print(m['name'], pi, 'mat', p.get('material'), 'verts', len(pos), 'wsum<0.5', round(float((w.sum(1) < 0.5).mean()), 3),
              'top joints', top.tolist(), 'y', pos[:, 1].min().round(2), pos[:, 1].max().round(2))
