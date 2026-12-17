"""Lane B2: quick look at a body map on a family's locked layout, before any build: texels splatted orthographically
by their bind-pose position (front x/y, right side z/y, back, top x/z), nearest-to-camera wins, one sheet. Builds the
layout's 2048 raster cache (work/raster2048_<layout>.npz, the b2_* scripts' cache) when missing.
Usage: splat.py <family> <map png> <out png> [TEXPASS config, default texpass.json]"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

CREATURES = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
family, src, out = sys.argv[1:4]
cfg = sys.argv[4] if len(sys.argv) > 4 else 'texpass.json'
HERE = CREATURES / f'rob_{family}_claude'
sys.path.insert(0, str(HERE / 'scripts'))
import texlib  # noqa: E402

layout_path = HERE / json.loads((HERE / cfg).read_text())['layout']
lay = np.load(layout_path)
cache = HERE / 'work' / f'raster2048_{layout_path.stem}.npz'
if not cache.exists():
    tri_id, bary = texlib.raster(lay['uv'], 2048)
    np.savez_compressed(cache, tri_id=tri_id, bary=bary)
r = np.load(cache)
tri, bary = r['tri_id'], r['bary']
img = np.asarray(Image.open(src).convert('RGB').resize((2048, 2048), Image.LANCZOS), np.uint8)
ys, xs = np.nonzero(tri >= 0)
P = (lay['xyz'][tri[ys, xs]] * bary[ys, xs][:, :, None]).sum(1)
C = img[ys, xs]
lo, hi = P.min(0), P.max(0)
ext = float((hi - lo).max())
N = 700


def view(u, v, depth):
    """u, v image axes (u right, v up), depth larger = nearer."""
    im = np.full((N, N, 3), 60, np.uint8)
    zb = np.full((N, N), -np.inf)
    iu = ((u - u.min()) / ext * (N - 20) + 10).astype(int)
    iv = (N - 10 - (v - v.min()) / ext * (N - 20)).astype(int)
    order = np.argsort(depth)
    for d in (0, 1):
        im[np.clip(iv[order] + d, 0, N - 1), np.clip(iu[order], 0, N - 1)] = C[order]
        im[np.clip(iv[order], 0, N - 1), np.clip(iu[order] + d, 0, N - 1)] = C[order]
    return im


x, y, z = P[:, 0], P[:, 1], P[:, 2]
views = [view(x, y, z), view(z, y, x), view(-x, y, -z), view(x, -z, y)]
sheet = np.concatenate(views, 1)
Image.fromarray(sheet).save(out)
print('WROTE', out, 'views front(+z) | right(+x) | back | top')
