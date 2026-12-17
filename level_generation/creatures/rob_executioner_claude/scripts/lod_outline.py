#!/usr/bin/env python3
"""Quick LOD outline check in the bind pose (gltf venv): silhouettes of the body mesh (LOD0) and of LOD n (mesh
extras openyamm_lods) rasterised front, side and three-quarter at a figure height of PX pixels; outline % = XOR area /
LOD0 area, worst of the three views (the ladder's audit renders the posed model; this tracks it for tuning).
Args: <glb> [lod index 1..3, default 1] [PX, default 450]"""
import json, struct, sys
import numpy as np
from PIL import Image, ImageDraw
P_ = sys.argv[1]; LOD = int(sys.argv[2]) if len(sys.argv) > 2 else 1; PX = int(sys.argv[3]) if len(sys.argv) > 3 else 450
data = open(P_, 'rb').read(); jl = struct.unpack_from('<I', data, 12)[0]; doc = json.loads(data[20:20 + jl])
binary = data[28 + jl:]
CT = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}


def read(ai):
    a = doc['accessors'][ai]; bv = doc['bufferViews'][a['bufferView']]; dt = np.dtype(CT[a['componentType']]); n = NC[a['type']]
    base = bv.get('byteOffset', 0) + a.get('byteOffset', 0); stride = bv.get('byteStride', dt.itemsize * n)
    if stride == dt.itemsize * n:
        return np.frombuffer(binary[base:base + a['count'] * stride], dt).reshape(a['count'], n)
    raw = np.frombuffer(binary[base:base + a['count'] * stride], np.uint8).reshape(a['count'], stride)
    return raw[:, :dt.itemsize * n].copy().view(dt).reshape(a['count'], n)


def mesh_tris(m):
    out = []
    for p in m['primitives']:
        V = read(p['attributes']['POSITION']).astype(float); F = read(p['indices']).reshape(-1, 3)
        out.append(V[F])
    return np.concatenate(out)


body = next(m for m in doc['meshes'] if 'openyamm_lods' in m.get('extras', {}))
T0 = mesh_tris(body); T1 = mesh_tris(doc['meshes'][body['extras']['openyamm_lods'][LOD - 1]])
lo = T0.reshape(-1, 3).min(0); hi = T0.reshape(-1, 3).max(0); k = PX / (hi[1] - lo[1])
res = []
for name, yaw in (('front', 0.0), ('side', 90.0), ('q34', 45.0)):
    c, s = np.cos(np.radians(yaw)), np.sin(np.radians(yaw))
    def sil(T):
        x = (T[..., 0] * c + T[..., 2] * s); y = T[..., 1]
        im = Image.new('1', (PX * 2, PX + 20), 0); d = ImageDraw.Draw(im)
        for tx, ty in zip(x, y):
            d.polygon([(float(PX + xx * k), float(PX + 10 - (yy - lo[1]) * k)) for xx, yy in zip(tx, ty)], fill=1)
        return np.asarray(im)
    a, b = sil(T0), sil(T1)
    res.append((name, 100.0 * (a ^ b).sum() / a.sum()))
print('OUTLINE LOD%d' % LOD, ' '.join(f'{n} {v:.2f}%' for n, v in res), 'worst %.2f%%' % max(v for _, v in res),
      'faces', len(T0), len(T1))
