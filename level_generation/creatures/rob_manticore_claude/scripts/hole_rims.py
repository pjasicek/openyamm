"""Paint out the dark rims Meshy left round the two wing holes (closed by fill_holes.py): for every LOD0 wing triangle
that bordered a hole, a 4-texel band along its UV edge on the hole is replaced by the texels 7 px further inside the
same triangle (toward its third corner), on the base colour (2048) and the normal and metal_rough maps (1024).
Usage: hole_rims.py <glb with the holes open> <maps prefix in> <maps prefix out>"""
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

glbf, src, dst = sys.argv[1:4]
G = Glb(glbf)
p = G.doc['meshes'][0]['primitives'][1]
P = G.accessor(p['attributes']['POSITION'])
UV = G.accessor(p['attributes']['TEXCOORD_0'])
T = G.accessor(p['indices']).reshape(-1, 3)
key = np.round(P / 1e-5).astype(np.int64)
_, weld = np.unique(key, axis=0, return_inverse=True)
weld = weld.ravel()
cnt = defaultdict(int)
for t in weld[T]:
    for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
        cnt[tuple(sorted((a, b)))] += 1
segs = []   # (uv a, uv b, uv third) in 2048 texels
for tri in T:
    w = weld[tri]
    for i in range(3):
        a, b, c = i, (i + 1) % 3, (i + 2) % 3
        if cnt[tuple(sorted((w[a], w[b])))] == 1:
            segs.append((UV[tri[a]] * 2048, UV[tri[b]] * 2048, UV[tri[c]] * 2048))
print('RIM EDGES', len(segs), [(a.round().tolist(), b.round().tolist()) for a, b, _ in segs])


def plan(size):
    f = size / 2048.0
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float64)
    dst_idx, src_idx = [], []
    for a, b, c in segs:
        a, b, c = a * f, b * f, c * f
        lo = np.floor(np.minimum(a, b) - 6 * f).astype(int).clip(0, size - 1)
        hi = np.ceil(np.maximum(a, b) + 6 * f).astype(int).clip(0, size - 1)
        ys, xs = yy[lo[1]:hi[1] + 1, lo[0]:hi[0] + 1].ravel(), xx[lo[1]:hi[1] + 1, lo[0]:hi[0] + 1].ravel()
        d = b - a
        L = np.linalg.norm(d)
        if L < 1e-6:
            continue
        u = ((xs - a[0]) * d[0] + (ys - a[1]) * d[1]) / L ** 2
        nrm = np.array([-d[1], d[0]]) / L
        if np.dot(c - a, nrm) < 0:
            nrm = -nrm                                   # toward the triangle's inside
        dist = (xs - a[0]) * nrm[0] + (ys - a[1]) * nrm[1]
        sel = (u >= -0.02) & (u <= 1.02) & (np.abs(dist) <= 4 * f)
        sx = np.clip(np.round(xs[sel] + nrm[0] * 7 * f), 0, size - 1).astype(int)
        sy = np.clip(np.round(ys[sel] + nrm[1] * 7 * f), 0, size - 1).astype(int)
        dst_idx.append((ys[sel].astype(int), xs[sel].astype(int)))
        src_idx.append((sy, sx))
    return dst_idx, src_idx


for name in ('basecolor', 'normal', 'metal_rough'):
    im = np.asarray(Image.open(f'{src}_{name}.png').convert('RGB')).copy()
    orig = im.copy()
    dsts, srcs = plan(im.shape[0])
    for (dy, dx), (sy, sx) in zip(dsts, srcs):
        im[dy, dx] = orig[sy, sx]
    Image.fromarray(im).save(f'{dst}_{name}.png')
    print('RIMS', name, sum(len(d[0]) for d in dsts), 'texels')
