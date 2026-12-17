#!/usr/bin/env python3
"""T -> R phase, lane B1: triangle count and position extent of each primitive of a GLB mesh, with a histogram of
triangle centroid heights, to see what a head split put into the head primitive.
Usage: t2r_prim_extent.py <glb> <mesh name>"""
import json
import struct
import sys

import numpy as np

raw = open(sys.argv[1], 'rb').read()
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


mesh = next(m for m in doc['meshes'] if m.get('name') == sys.argv[2])
for i, p in enumerate(mesh['primitives']):
    pos = acc(p['attributes']['POSITION'])
    idx = acc(p['indices']).astype(np.int64).reshape(-1, 3)
    c = pos[idx].mean(1)
    hist = np.histogram(c[:, 1], bins=10, range=(0, 2.0))[0]
    print('primitive', i, 'material', doc['materials'][p['material']].get('name'), 'tris', len(idx),
          'x', c[:, 0].min().round(3), c[:, 0].max().round(3), 'y', c[:, 1].min().round(3), c[:, 1].max().round(3))
    print('   centroid y histogram 0-2 m by 0.2:', hist.tolist())
