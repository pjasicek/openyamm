#!/usr/bin/env python3
"""rob_dragon T2R (lane B3): final maps of one texture set, as rise_of_baa/scripts/l6_finalize.py on that set's layout:
textures/rob_<set>_a_final_{basecolor,normal,metal_rough,region_mask}.png from rob_<set>_a_raw_graded (re-padded from
the covered texels at 2K), _normal_1k, _metal_rough_1k and _region_mask, and the base's burn map (openyamm_burn_map) carried onto the layout by resample.py
(work/approved_<set>_burn.png), then gutter_fill.py last on every map.
Usage: dragon_finalize.py <set: body|wings|head>"""
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from dragon_masks import refine

HERE = Path(__file__).resolve().parents[1]
CREATURES = HERE.parent
T = HERE / 'textures'
SET = sys.argv[1]
LAYOUT = {'body': 'uv_body1', 'wings': 'uv_wings1', 'head': 'uv_head2'}[SET]
p = f'rob_{SET}_a'
pairs = {'basecolor': f'{p}_raw_graded.png', 'normal': f'{p}_normal_1k.png', 'metal_rough': f'{p}_metal_rough_1k.png',
         'region_mask': f'{p}_region_mask.png', 'burn': f'../work/approved_{SET}_burn.png'}
outs = []
for kind, name in pairs.items():
    dst = T / f'{p}_final_{kind}.png'
    if kind == 'basecolor':
        img = np.asarray(Image.open(T / name).convert('RGB'))
        cov = np.load(HERE / 'work' / f'raster_{SET}{img.shape[0]}.npz')['tri_id'] >= 0
        _, (py, px) = ndimage.distance_transform_edt(~cov, return_indices=True)
        Image.fromarray(img[py, px]).save(dst)
    elif kind == 'region_mask':
        refine(SET, T / name, dst)
    else:
        shutil.copyfile(T / name, dst)
    outs.append(str(dst))
subprocess.run([sys.executable, str(CREATURES / 'claude_shared' / 'gutter_fill.py'), str(HERE / 'work' / f'{LAYOUT}.npz'),
                *outs, '--in-place'], check=True)
print('FINAL', SET, LAYOUT)
