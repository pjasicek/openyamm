#!/usr/bin/env python3
"""Front-view width per height band: the mesh (vertices projected on X, Blender Z up) against a master's alpha
silhouette (01_front), both as a fraction of their own height. Also the side-view length per band against 04_right.

    width_vs_front.py <mesh.glb> <01_front.png> <04_right.png>
"""
import sys

import numpy as np
from PIL import Image
from pygltflib import GLTF2


def glb_points(path):
    g = GLTF2().load(path)
    blob = g.binary_blob()
    pts = []
    for m in g.meshes:
        for p in m.primitives:
            a = g.accessors[p.attributes.POSITION]
            bv = g.bufferViews[a.bufferView]
            off = (bv.byteOffset or 0) + (a.byteOffset or 0)
            pts.append(np.frombuffer(blob, np.float32, a.count * 3, off).reshape(-1, 3))
    p = np.concatenate(pts)
    return np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1)   # glTF (x, y up, z) -> Blender (x, -z, y)


def mask_bands(png, bands):
    a = np.array(Image.open(png).convert('RGBA'))[..., 3] > 128
    ys, xs = np.nonzero(a)
    top, bot = ys.min(), ys.max()
    h = bot - top + 1
    out = []
    for lo, hi in bands:
        rows = a[int(bot - hi * h):int(bot - lo * h) + 1]
        cols = np.nonzero(rows.any(0))[0]
        out.append((cols.max() - cols.min() + 1) / h if len(cols) else 0)
    return out


def mesh_bands(p, axis, bands):
    z = p[:, 2]
    h = z.max() - z.min()
    out = []
    for lo, hi in bands:
        sel = (z >= z.min() + lo * h) & (z <= z.min() + hi * h)
        v = p[sel, axis]
        out.append((v.max() - v.min()) / h if len(v) else 0)
    return out


def main():
    bands = [(f / 10, f / 10 + 0.1) for f in range(10)]
    p = glb_points(sys.argv[1])
    fm = mask_bands(sys.argv[2], bands)
    fx = mesh_bands(p, 0, bands)
    sm = mask_bands(sys.argv[3], bands)
    sx = mesh_bands(p, 1, bands)
    print('BAND  front: mesh  01   ratio | side: mesh  04   ratio   (width / own height)')
    for (lo, hi), a, b, c, d in zip(bands, fx, fm, sx, sm):
        print(f'{lo:.1f}-{hi:.1f}  {a:.3f} {b:.3f} {a / b if b else 0:5.2f} | {c:.3f} {d:.3f} '
              f'{c / d if d else 0:5.2f}')
    print('MESH size x %.3f y %.3f z %.3f' % tuple(p.max(0) - p.min(0)))


if __name__ == '__main__':
    main()
