#!/usr/bin/env python3
"""Lane L6: lift the baked AO on the head (textures/tp_ao_2k.png) where the base hides shells under the skin (a
beard or mask layer under the face): the short-range bake then blackens face texels, and the grade multiplies that in
as dark patches. Texels of LOD0 triangles whose bind-pose centre lies above --ymin take max(AO, --floor).
The baked map is kept once as textures/tp_ao_2k_baked.png. Re-run l6_compose.py afterwards.
Usage: l6_ao_fix.py <family> [--ymin 1.45] [--floor 0.85]"""
import argparse
import shutil
from pathlib import Path

import numpy as np
from PIL import Image

CREATURES = Path(__file__).resolve().parents[2]
ap = argparse.ArgumentParser()
ap.add_argument('family')
ap.add_argument('--ymin', type=float, default=1.45)
ap.add_argument('--floor', type=float, default=0.85)
a = ap.parse_args()
HERE = CREATURES / f'rob_{a.family}_claude'
T = HERE / 'textures'
baked = T / 'tp_ao_2k_baked.png'
if not baked.exists():
    shutil.copyfile(T / 'tp_ao_2k.png', baked)
ao = np.asarray(Image.open(baked).convert('L'), np.float32) / 255
S = ao.shape[0]
r = np.load(HERE / 'work' / f'raster{S}.npz')
tri_id = r['tri_id']
cen = np.load(HERE / 'work' / 'uv_rob1.npz')['xyz'].mean(1)
head = np.zeros(ao.shape, bool)
cov = tri_id >= 0
head[cov] = cen[tri_id[cov], 1] >= a.ymin
from scipy import ndimage  # noqa: E402
w = ndimage.gaussian_filter(head.astype(np.float32), 2.0)
out = ao * (1 - w) + np.maximum(ao, a.floor) * w
Image.fromarray(np.clip(out * 255 + 0.5, 0, 255).astype(np.uint8)).save(T / 'tp_ao_2k.png')
print('AO', a.family, 'head texels', int(head.sum()), 'mean before', round(float(ao[head].mean()), 3), 'after',
      round(float(out[head].mean()), 3))
