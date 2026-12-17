"""Probe the base head set (Guard primitive 1, 1K head paint, its material classes): per texel bind-pose position from
the head UVs, then hue/saturation/height statistics per class, to set the head region rules.
Writes work/head_raster1024.npz (tri_id, bary, head corner positions xyz). Usage: head_probe.py"""
from pathlib import Path

import numpy as np
from PIL import Image

import texlib
from glb import Glb

HERE = Path(__file__).resolve().parents[1]
g = Glb(HERE / 'base' / 'mm6_gua.glb')
pr = g.doc['meshes'][0]['primitives'][1]
pos = g.accessor(pr['attributes']['POSITION']).astype(np.float64)
uv = g.accessor(pr['attributes']['TEXCOORD_0']).astype(np.float64)
tri = g.accessor(pr['indices']).reshape(-1, 3)
tri_id, bary = texlib.raster(uv[tri], 1024)
np.savez_compressed(HERE / 'work' / 'head_raster1024.npz', tri_id=tri_id, bary=bary, xyz=pos[tri])
cov = tri_id >= 0
P = np.zeros((1024, 1024, 3))
P[cov] = (pos[tri][tri_id[cov]] * bary[cov][:, :, None]).sum(1)
col = np.asarray(Image.open(HERE / 'base' / 'textures' / 'gua_head_basecolor.png').convert('RGB'))
cls = np.asarray(Image.open(HERE / 'base' / 'textures' / 'gua_head_material_classes.png'))
hsv = np.asarray(Image.fromarray(col).convert('HSV'), np.float64)
H, S, V = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255, hsv[..., 2] / 255
print('head y range', P[cov, 1].min().round(3), P[cov, 1].max().round(3), 'z range', P[cov, 2].min().round(3),
      P[cov, 2].max().round(3))
for c in np.unique(cls[cov]):
    s = cov & (cls == c)
    print(f'class {c}: texels {s.sum()} y p5/p50/p95 {np.percentile(P[s, 1], [5, 50, 95]).round(3)}'
          f' hue p50 {np.median(H[s]):.0f} sat p50 {np.median(S[s]):.2f} val p50 {np.median(V[s]):.2f}')
for y0 in np.arange(1.56, 1.88, 0.02):
    s = cov & (P[..., 1] >= y0) & (P[..., 1] < y0 + 0.02)
    if s.sum():
        print(f'y {y0:.2f}: texels {s.sum():6d} hue p50 {np.median(H[s]):5.0f} sat {np.median(S[s]):.2f} val {np.median(V[s]):.2f}'
              f' classes {np.bincount(cls[s], minlength=10)[[0, 1, 8, 9]].tolist()}')
