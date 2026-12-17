#!/usr/bin/env python3
"""Where on the model are a base colour's red texels (sash red and stray red smears)? white_on_chest.py adapted to red:
per triangle of the LOD0 meshes using the given material (bind pose), every texel in the triangle's UV footprint that
is red (R well above G and B) and whose position lies in a 3D box; grouped by UV and listed with their 3D extent.
Optional 5th argument: write a PNG mask (base colour size) of the hits.
Usage: red_on_chest.py <glb> <material> <base png> <x0,y0,z0,x1,y1,z1> [mask png]"""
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
mask_out = sys.argv[5] if len(sys.argv) > 5 else None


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
r, g, bl = img[..., 0], img[..., 1], img[..., 2]
# red and pink, not the brown leather (orange hue, about +17 degrees)
hue = np.degrees(np.arctan2(np.sqrt(3) * (g - bl), 2 * r - g - bl))
red = (r - np.maximum(g, bl) > 0.08) & (r > 0.3) & (hue > -30) & (hue < 9)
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
            wk = red[iy, ix]
            for (px_, py_), (b1, b2) in zip(pts[wk], bc[wk]):
                pos = q[0] + b1 * (q[1] - q[0]) + b2 * (q[2] - q[0])
                hits.append((px_ / S, py_ / S, *pos))
hits = np.array(hits)
print('red texels in box', len(hits))
if len(hits):
    G = 1024  # grouping grid (texels of a 1024 map), 1 dilation step
    gy = np.clip((hits[:, 1] % 1) * G, 0, G - 1).astype(int); gx = np.clip((hits[:, 0] % 1) * G, 0, G - 1).astype(int)
    m = np.zeros((G, G), bool)
    m[gy, gx] = True
    lab, n = ndimage.label(ndimage.binary_dilation(m, iterations=1))
    g_ = lab[gy, gx]
    for k in range(1, n + 1):
        h = hits[g_ == k]
        if len(h) < 20:
            continue
        print('group %d texels %5d  px x %4d-%4d y %4d-%4d  pos x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f'
              % (k, len(h), h[:, 0].min() * S, h[:, 0].max() * S, h[:, 1].min() * S, h[:, 1].max() * S,
                 h[:, 2].min(), h[:, 2].max(), h[:, 3].min(), h[:, 3].max(), h[:, 4].min(), h[:, 4].max()))
    if mask_out:
        out = np.zeros((S, S), np.uint8)
        out[np.clip((hits[:, 1] * S).astype(int) % S, 0, S - 1), np.clip((hits[:, 0] * S).astype(int) % S, 0, S - 1)] = 255
        Image.fromarray(out).save(mask_out)
