"""Diagnostic: the runtime GLB's own head primitive (rest positions, its TEXCOORD_0) rendered front-on with its own
head base colour, flat light, to tell UV faults from pose faults. Args: <glb> <out png>"""
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'tools'))
import build_actor_lods as bal

doc, binary = bal.read_glb(Path(sys.argv[1]))
mesh = next(m for m in doc['meshes'] if m.get('name') == 'Archpriest')
mats = [m['name'] for m in doc['materials']]
prim = next(p for p in mesh['primitives'] if mats[p['material']] == 'ArchpriestHead_A')
a = prim['attributes']
pos = np.frombuffer(bal.accessor_bytes(doc, binary, a['POSITION']), np.float32).reshape(-1, 3)
uv = np.frombuffer(bal.accessor_bytes(doc, binary, a['TEXCOORD_0']), np.float32).reshape(-1, 2)
ct = doc['accessors'][prim['indices']]['componentType']
tri = np.frombuffer(bal.accessor_bytes(doc, binary, prim['indices']), {5123: np.uint16, 5125: np.uint32}[ct]).reshape(-1, 3)
img_i = doc['textures'][doc['materials'][prim['material']]['pbrMetallicRoughness']['baseColorTexture']['index']]['source']
bv = doc['bufferViews'][doc['images'][img_i]['bufferView']]
tex = np.asarray(Image.open(io.BytesIO(binary[bv.get('byteOffset', 0):bv.get('byteOffset', 0) + bv['byteLength']])).convert('RGB')).astype(np.float32)
th, tw = tex.shape[:2]
# glTF: +y up, +z front; front view looks along -z
R = 700
c = pos[:, :2]; lo = c.min(0); hi = c.max(0)
cx, cy = (lo + hi) / 2; span = max(hi - lo) * 1.05
sx = (pos[:, 0] - cx) / span * R + R / 2; sy = R / 2 - (pos[:, 1] - cy) / span * R; z = pos[:, 2]
img = np.full((R, R, 3), 60.0); zb = np.full((R, R), -1e9)
for t in tri:
    xs, ys = sx[t], sy[t]
    x0, x1 = int(max(xs.min(), 0)), int(min(xs.max() + 1, R - 1)); y0, y1 = int(max(ys.min(), 0)), int(min(ys.max() + 1, R - 1))
    if x1 < x0 or y1 < y0: continue
    gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5)
    d = (ys[1] - ys[2]) * (xs[0] - xs[2]) + (xs[2] - xs[1]) * (ys[0] - ys[2])
    if abs(d) < 1e-12: continue
    l0 = ((ys[1] - ys[2]) * (gx - xs[2]) + (xs[2] - xs[1]) * (gy - ys[2])) / d
    l1 = ((ys[2] - ys[0]) * (gx - xs[2]) + (xs[0] - xs[2]) * (gy - ys[2])) / d
    l2 = 1 - l0 - l1; m = (l0 >= 0) & (l1 >= 0) & (l2 >= 0)
    zz = l0 * z[t[0]] + l1 * z[t[1]] + l2 * z[t[2]]
    sub = zb[y0:y1 + 1, x0:x1 + 1]; m &= zz > sub
    if not m.any(): continue
    sub[m] = zz[m]
    u = l0[m] * uv[t[0], 0] + l1[m] * uv[t[1], 0] + l2[m] * uv[t[2], 0]
    v = l0[m] * uv[t[0], 1] + l1[m] * uv[t[1], 1] + l2[m] * uv[t[2], 1]
    img[y0:y1 + 1, x0:x1 + 1][m] = tex[np.clip((v * th).astype(int), 0, th - 1), np.clip((u * tw).astype(int), 0, tw - 1)]
Image.fromarray(img.astype(np.uint8)).save(sys.argv[2])
print('GLBHEAD', sys.argv[2], len(tri), 'triangles')
