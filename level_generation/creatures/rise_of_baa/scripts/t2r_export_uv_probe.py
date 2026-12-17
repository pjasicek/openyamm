#!/usr/bin/env python3
"""T -> R phase, lane B1: sample an exported GLB's own base colour at its own UVs for the vertices of one mesh
primitive inside a box (bind pose), to tell a paint fault from a UV fault: prints the mean colour and the hue classes
of the sampled texels, and the UV bounds.
Usage: t2r_export_uv_probe.py <glb> <mesh name> <primitive> <xlo> <xhi> <ylo> <yhi> [--front]"""
import io
import json
import struct
import sys

import numpy as np
from PIL import Image

path, mesh_name, prim = sys.argv[1], sys.argv[2], int(sys.argv[3])
xlo, xhi, ylo, yhi = (float(v) for v in sys.argv[4:8])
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
    out = np.ndarray((a['count'], k), dt, raw, start, (stride, dt.itemsize))
    return out.astype(np.float64) if dt == np.float32 else out.astype(np.int64)


mesh = next(m for m in doc['meshes'] if m.get('name') == mesh_name)
p = mesh['primitives'][prim]
pos = acc(p['attributes']['POSITION'])
uv = acc(p['attributes']['TEXCOORD_0'])
nrm = acc(p['attributes']['NORMAL'])
mat = doc['materials'][p['material']]
tex = doc['textures'][mat['pbrMetallicRoughness']['baseColorTexture']['index']]
bv = doc['bufferViews'][doc['images'][tex['source']]['bufferView']]
img = np.asarray(Image.open(io.BytesIO(raw[binoff + bv.get('byteOffset', 0):
                                          binoff + bv.get('byteOffset', 0) + bv['byteLength']])).convert('RGB'))
H, W = img.shape[:2]
sel = (pos[:, 0] >= xlo) & (pos[:, 0] <= xhi) & (pos[:, 1] >= ylo) & (pos[:, 1] <= yhi)
if '--front' in sys.argv:
    sel &= nrm[:, 2] > 0.5
q = uv[sel]
c = img[np.clip((q[:, 1] * H).astype(int), 0, H - 1), np.clip((q[:, 0] * W).astype(int), 0, W - 1)]
hsv = np.asarray(Image.fromarray(c[None].astype(np.uint8)).convert('HSV'), np.float32)[0]
h, s, v = hsv[:, 0] * 360 / 255, hsv[:, 1] / 255, hsv[:, 2] / 255
print('material', mat.get('name'), 'image', W, 'x', H, 'vertices', int(sel.sum()),
      'uv bounds', q.min(0).round(3).tolist(), q.max(0).round(3).tolist())
print('mean rgb', c.mean(0).round().astype(int).tolist(), 'blue %', round(100 * float(((h >= 200) & (h <= 265) & (s > 0.3)).mean()), 1),
      'tan %', round(100 * float(((h >= 8) & (h < 40) & (s >= 0.2) & (s <= 0.78) & (v > 0.33)).mean()), 1))
