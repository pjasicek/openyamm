"""Carries an image painted on the base head UVs (Guard #1 of the base GLB) to the new head layout work/uv_head1.npz,
texel by texel through the same triangles (for comparisons and region transfer).
Usage: head_carry.py <image on old head UVs> <out png> [size 1024]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import texlib  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
src, out = sys.argv[1], sys.argv[2]
S = int(sys.argv[3]) if len(sys.argv) > 3 else 1024
before = np.load(HERE / 'work' / 'head_before.npz')
layout = np.load(HERE / 'work' / 'uv_head1.npz')
assert (layout['tri'] == before['tri']).all()
path = HERE / 'work' / f'head1_raster{S}.npz'
if not path.exists():
    tri_id, bary = texlib.raster(layout['uv'], S)
    np.savez_compressed(path, tri_id=tri_id, bary=bary)
r = np.load(path)
tri_id, bary = r['tri_id'], r['bary']
cov = tri_id >= 0
old_uv = before['uv'][before['tri']]
uv = (old_uv[tri_id[cov]] * bary[cov][:, :, None]).sum(1)
img = np.asarray(Image.open(src).convert('RGB'), np.float64)
res = np.zeros((S, S, 3))
res[cov] = texlib.bilinear(img, uv)
res = texlib.pad(res, cov)
Image.fromarray(np.clip(res + 0.5, 0, 255).astype(np.uint8)).save(out)
print('WROTE', out)
