#!/usr/bin/env python3
"""Bind-pose 3D position of every texel covered by the LOD0 triangles of one material: writes an (S, S, 4) float32 npy
(x, y, z, covered 0/1), S the base colour's size. Shared by the red-smear locate and clean steps.
Usage: texel_positions.py <glb> <material> <size> <out.npy>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from polish_glb_images import read  # noqa: E402

CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}


def acc(doc, blob, i):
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


def texel_positions(glb, mat_name, S):
    doc, blob = read(glb)
    mi = next(i for i, m in enumerate(doc['materials']) if m['name'] == mat_name)
    out = np.zeros((S, S, 4), np.float32)
    for mesh in doc['meshes']:
        if 'LOD' in mesh['name'] or 'Shadow' in mesh['name']:
            continue
        for p in mesh['primitives']:
            if p.get('material') != mi:
                continue
            P = acc(doc, blob, p['attributes']['POSITION'])
            U = acc(doc, blob, p['attributes']['TEXCOORD_0'])
            tri = acc(doc, blob, p['indices']).astype(int).reshape(-1, 3)
            for k in range(len(tri)):
                t = U[tri[k]] * S; q = P[tri[k]]
                x0, y0 = np.floor(t.min(0)).astype(int); x1, y1 = np.ceil(t.max(0)).astype(int)
                xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
                pts = np.stack([xs.ravel(), ys.ravel()], 1)
                m_ = np.array([[t[1, 0] - t[0, 0], t[2, 0] - t[0, 0]], [t[1, 1] - t[0, 1], t[2, 1] - t[0, 1]]])
                if abs(np.linalg.det(m_)) < 1e-12:
                    continue
                bc = np.linalg.solve(m_, (pts - t[0]).T).T
                ok = (bc[:, 0] >= -1e-6) & (bc[:, 1] >= -1e-6) & (bc.sum(1) <= 1 + 1e-6)
                pts, bc = pts[ok], bc[ok]
                ix = np.clip(pts[:, 0].astype(int), 0, S - 1); iy = np.clip(pts[:, 1].astype(int), 0, S - 1)
                pos = q[0] + bc[:, :1] * (q[1] - q[0]) + bc[:, 1:2] * (q[2] - q[0])
                out[iy, ix, :3] = pos
                out[iy, ix, 3] = 1
    return out


if __name__ == '__main__':
    np.save(sys.argv[4], texel_positions(sys.argv[1], sys.argv[2], int(sys.argv[3])))
