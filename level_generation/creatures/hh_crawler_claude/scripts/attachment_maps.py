#!/usr/bin/env python3
"""Resample atlas maps onto an attachment's own UVs. The attachment (a rigid add-on GLB) was laid out and painted as
part of the body's shared atlas (scripts/uv_layout.py joins it in; its per-triangle atlas UVs are in
work/<name>_atlas_uv.npz, Blender v-up, GLB face order); the attachment GLB keeps its own geometry, UVs and LODs and
only gets new images. Every texel of the own-UV image inside a triangle takes the atlas texel at the same barycentric
point (bilinear); overlapping own-UV triangles (the pods share one UV) take the last one. Gutters are filled with the
nearest island texel (gutter_fill.pad).
Usage: attachment_maps.py <att npz (tri, uv_own)> <atlas uv npz> <size> <out_dir> <suffix> <atlas map.png> [...]
Writes <out_dir>/<map stem>_<suffix>.png at size x size for each map."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared'))
from gutter_fill import coverage, pad   # noqa: E402

att = np.load(sys.argv[1]); atlas = np.load(sys.argv[2])['tri_uv']
size = int(sys.argv[3]); out = Path(sys.argv[4]); suffix = sys.argv[5]; maps = sys.argv[6:]
own = att['uv_own'][att['tri']]                       # T x 3 x 2, glTF v-down
assert len(own) == len(atlas), (len(own), len(atlas))
src = atlas.copy(); src[..., 1] = 1 - src[..., 1]     # -> v-down
ty = np.full((size, size), -1, np.int64); bary = np.zeros((size, size, 3))
for t, tri in enumerate(own):
    p = tri * size - 0.5                              # texel centres
    lo = np.floor(p.min(0)).astype(int) - 1; hi = np.ceil(p.max(0)).astype(int) + 1
    lo = np.clip(lo, 0, size - 1); hi = np.clip(hi, 0, size - 1)
    xs, ys = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1))
    a, b, c = p
    den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
    if abs(den) < 1e-12:
        continue
    l0 = ((b[1] - c[1]) * (xs - c[0]) + (c[0] - b[0]) * (ys - c[1])) / den
    l1 = ((c[1] - a[1]) * (xs - c[0]) + (a[0] - c[0]) * (ys - c[1])) / den
    l2 = 1 - l0 - l1
    e = -0.02
    inside = (l0 >= e) & (l1 >= e) & (l2 >= e)
    ty[ys[inside], xs[inside]] = t
    bary[ys[inside], xs[inside]] = np.stack([l0, l1, l2], -1)[inside]
valid = ty >= 0
covered = coverage(own, size, size) | valid
print('ATT texels', int(valid.sum()), 'of', size * size)
for m in maps:
    img = np.asarray(Image.open(m)); H, W = img.shape[:2]
    chan = img.reshape(H, W, -1).astype(np.float32)
    res = np.zeros((size, size, chan.shape[2]), np.float32)
    tv = ty[valid]; bw = bary[valid]
    uvp = np.einsum('nk,nkj->nj', bw, src[tv])        # atlas uv per texel
    x = np.clip(uvp[:, 0] * W - 0.5, 0, W - 1); y = np.clip(uvp[:, 1] * H - 0.5, 0, H - 1)
    x0 = np.floor(x).astype(int); y0 = np.floor(y).astype(int)
    x1 = np.minimum(x0 + 1, W - 1); y1 = np.minimum(y0 + 1, H - 1); fx = (x - x0)[:, None]; fy = (y - y0)[:, None]
    val = (chan[y0, x0] * (1 - fx) * (1 - fy) + chan[y0, x1] * fx * (1 - fy) + chan[y1, x0] * (1 - fx) * fy
           + chan[y1, x1] * fx * fy)
    res[valid] = val
    res = np.clip(res + 0.5, 0, 255).astype(np.uint8)
    res = pad(res if res.shape[2] > 1 else res[..., 0], valid)
    mode = {1: 'L', 3: 'RGB', 4: 'RGBA'}[chan.shape[2]]
    o = out / f'{Path(m).stem}_{suffix}.png'
    Image.fromarray(res, mode).save(o)
    print('WROTE', o)
