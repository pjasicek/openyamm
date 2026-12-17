#!/usr/bin/env python3
"""Step 4 (2026-12-11): the body-set hood and short mantle (the cloak piece that scripts/cloak_cut.py keeps) scaled by
its own value factor after compose_tier.py's value_gain. B's no-cloak paint needed value_gain 0.47 for the torso and
legs to meet Maestro, which took the hood from Maestro's light grey to dark grey; B's hood stays at the 0.62 it had
(factor 0.62 / 0.47). Texels whose centre lies in a hood triangle (work/raster2048.npz on rob.json "before_glb" LOD0,
the upload's triangle order) take the factor; a 2-texel feather outside. border_fill.py runs later.
Usage (project folder): hood_value.py <tier> <factor>"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / 'scripts'))
from glb import Glb  # noqa: E402
from cloak_cut import lod0_labels  # noqa: E402

t, factor = sys.argv[1], float(sys.argv[2])
CFG = json.load(open(HERE / 'rob.json'))
_, T, in_cloak, hood = lod0_labels(Glb(str(HERE / CFG['before_glb'])))
hood_t = in_cloak[T].all(1) & hood[T].all(1)
tid = np.load(HERE / 'work' / 'raster2048.npz')['tri_id']
cov = tid >= 0
assert tid.max() < len(T), (tid.max(), len(T))
sel = np.zeros(tid.shape, bool)
sel[cov] = hood_t[tid[cov]]
p = HERE / 'textures' / f'rob_{t}_raw_graded.png'
col = np.asarray(Image.open(p).convert('RGB'), np.float64)
assert col.shape[:2] == tid.shape, (col.shape, tid.shape)
w = np.where(sel, 1.0, np.where(ndimage.binary_dilation(sel, iterations=2) & cov,
                                ndimage.gaussian_filter(sel.astype(np.float64), 1.0), 0.0))
lum0 = np.median(col[sel] @ [0.2126, 0.7152, 0.0722])
out = col * (1 + (factor - 1) * w[..., None])
Image.fromarray(np.clip(out, 0, 255).round().astype(np.uint8)).save(p)
print(f'{t}: hood and mantle {int(hood_t.sum())} triangles, {int(sel.sum())} texels x {factor:.3f}, '
      f'median luminance {lum0:.0f} -> {np.median(out[sel] @ [0.2126, 0.7152, 0.0722]):.0f}')
