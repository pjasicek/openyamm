#!/usr/bin/env python3
"""Where on the model are a base colour's white texels? Per triangle of the LOD0 meshes using the given material
(bind pose): the base colour at the UV centroid; the white ones inside a 3D box are grouped by UV and listed with
their 3D extent. Usage: white_on_chest.py <glb> <material> <base png> <x0,y0,z0,x1,y1,z1>"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
from polish_glb_images import read  # noqa: E402

CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
doc, blob = read(sys.argv[1])
mat_name, base_png = sys.argv[2], sys.argv[3]
b = [float(v) for v in sys.argv[4].split(',')]
lo, hi = np.array(b[:3]), np.array(b[3:])


def acc(i):
    a = doc['accessors'][i]
    v = doc['bufferViews'][a['bufferView']]
    n = NC[a['type']]
    dt = np.dtype(CT[a['componentType']])
    off = v.get('byteOffset', 0) + a.get('byteOffset', 0)
    stride = v.get('byteStride', dt.itemsize * n)
    raw = np.frombuffer(blob, np.uint8, count=stride * (a['count'] - 1) + dt.itemsize * n, offset=off)
    out = np.lib.stride_tricks.as_strided(raw, (a['count'], n * dt.itemsize), (stride, 1)).copy()
    out = out.view(dt).reshape(a['count'], n)
    if a.get('normalized') and dt.kind in 'iu':
        out = out.astype(float) / np.iinfo(dt).max
    return out.astype(float)


img = np.asarray(Image.open(base_png).convert('RGB')).astype(float) / 255
S = img.shape[0]
mx, mn = img.max(-1), img.min(-1)
white = (mx > 0.8) & ((mx - mn) / np.maximum(mx, 1e-4) < 0.2)
mi = next(i for i, m in enumerate(doc['materials']) if m['name'] == mat_name)
hits = []
for mesh in doc['meshes']:
    if 'LOD' in mesh['name'] or 'Shadow' in mesh['name']:
        continue
    for p in mesh['primitives']:
        if p.get('material') != mi:
            continue
        P = acc(p['attributes']['POSITION']); U = acc(p['attributes']['TEXCOORD_0']); I = acc(p['indices']).astype(int)
        tri = I.reshape(-1, 3)
        c = P[tri].mean(1)
        inbox = np.nonzero(np.all(c >= lo, 1) & np.all(c <= hi, 1))[0]
        print(mesh['name'], 'triangles', len(tri), 'in box', len(inbox))
        # every texel inside each triangle's UV footprint (bind pose position by barycentrics)
        for k in inbox:
            t = U[tri[k]] * S; q = P[tri[k]]
            x0, y0 = np.floor(t.min(0)).astype(int); x1, y1 = np.ceil(t.max(0)).astype(int)
            xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            pts = np.stack([xs.ravel(), ys.ravel()], 1)
            m_ = np.array([[t[1, 0] - t[0, 0], t[2, 0] - t[0, 0]], [t[1, 1] - t[0, 1], t[2, 1] - t[0, 1]]])
            if abs(np.linalg.det(m_)) < 1e-9:
                continue
            bc = np.linalg.solve(m_, (pts - t[0]).T).T
            ok = (bc[:, 0] >= 0) & (bc[:, 1] >= 0) & (bc.sum(1) <= 1)
            pts, bc = pts[ok], bc[ok]
            ix = np.clip(pts[:, 0].astype(int) % S, 0, S - 1); iy = np.clip(pts[:, 1].astype(int) % S, 0, S - 1)
            wk = white[iy, ix]
            for (px_, py_), (b1, b2) in zip(pts[wk], bc[wk]):
                pos = q[0] + b1 * (q[1] - q[0]) + b2 * (q[2] - q[0])
                hits.append((px_ / S, py_ / S, *pos, 0, py_ / S))
hits = np.array(hits)
if len(hits):
    m = np.zeros((256, 256), bool)
    m[np.clip((hits[:, 1] % 1) * 256, 0, 255).astype(int), np.clip((hits[:, 0] % 1) * 256, 0, 255).astype(int)] = True
    lab, n = ndimage.label(ndimage.binary_dilation(m, iterations=2))
    g = lab[np.clip((hits[:, 1] % 1) * 256, 0, 255).astype(int), np.clip((hits[:, 0] % 1) * 256, 0, 255).astype(int)]
    for k in range(1, n + 1):
        h = hits[g == k]
        print('group %d tris %3d  uv u %.4f-%.4f v %.4f-%.4f  pos x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f  min raw v %.4f'
              % (k, len(h), h[:, 0].min(), h[:, 0].max(), h[:, 1].min(), h[:, 1].max(), h[:, 2].min(), h[:, 2].max(),
                 h[:, 3].min(), h[:, 3].max(), h[:, 4].min(), h[:, 4].max(), h[:, 6].min()))
