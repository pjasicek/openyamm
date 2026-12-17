"""Rest-pose surface position per texel of a GLB's first mesh primitive (UV 0), rasterised at a given size, saved as
an .npz (pos: HxWx3 float32, NaN where no chart). Usage: posmap.py <glb> <size> <out npz>"""
import sys

import numpy as np
import pygltflib

path, size, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
g = pygltflib.GLTF2().load(path)
blob = g.binary_blob()
DT = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}


def acc(i):
    a = g.accessors[i]
    v = g.bufferViews[a.bufferView]
    n = NC[a.type]
    arr = np.frombuffer(blob, DT[a.componentType], a.count * n, (v.byteOffset or 0) + (a.byteOffset or 0))
    return arr.reshape(a.count, n) if n > 1 else arr


prim = g.meshes[0].primitives[0]
P = acc(prim.attributes.POSITION).astype(np.float64)
UV = acc(prim.attributes.TEXCOORD_0).astype(np.float64)
T = acc(prim.indices).reshape(-1, 3)
pos = np.full((size, size, 3), np.nan, np.float32)
px = UV * size - 0.5
for t in T:
    a, b, c = px[t]
    x0, x1 = int(np.floor(min(a[0], b[0], c[0]))), int(np.ceil(max(a[0], b[0], c[0])))
    y0, y1 = int(np.floor(min(a[1], b[1], c[1]))), int(np.ceil(max(a[1], b[1], c[1])))
    x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, size - 1), min(y1, size - 1)
    if x1 < x0 or y1 < y0:
        continue
    xs, ys = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
    d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
    if abs(d) < 1e-12:
        continue
    l0 = ((b[1] - c[1]) * (xs - c[0]) + (c[0] - b[0]) * (ys - c[1])) / d
    l1 = ((c[1] - a[1]) * (xs - c[0]) + (a[0] - c[0]) * (ys - c[1])) / d
    l2 = 1 - l0 - l1
    m = (l0 >= -0.02) & (l1 >= -0.02) & (l2 >= -0.02)
    p = l0[m, None] * P[t[0]] + l1[m, None] * P[t[1]] + l2[m, None] * P[t[2]]
    pos[ys[m], xs[m]] = p
np.savez_compressed(out, pos=pos)
print('POSMAP', out, 'covered', round(float(np.isfinite(pos[..., 0]).mean()), 3), 'bounds', P.min(0).round(3),
      P.max(0).round(3))
