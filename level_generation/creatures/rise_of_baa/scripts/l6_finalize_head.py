#!/usr/bin/env python3
"""Lane L6: final 1K head map files of the given tiers, gutter_fill.py last on every map (TEXTURE_QUALITY_PASS.md), on
the head layout work/uv_head1.npz: textures/<prefix>_<t>_final_{basecolor,normal,metal_rough,region_mask}.png from
<prefix>_<t>_raw_graded (or _raw_touched, l6_head_touch.py), _normal_1k, _metal_rough_1k and _region_mask (rob_soldier_claude/scripts/finalize_head.py
per family). Their presence switches the head step of l6_build.sh on.
Usage: l6_finalize_head.py <family> [--prefix rob_head] <tier> [<tier> ...]"""
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

CREATURES = Path(__file__).resolve().parents[2]
args = sys.argv[1:]
prefix = 'rob_head'
if '--prefix' in args:
    i = args.index('--prefix')
    prefix = args[i + 1]
    del args[i:i + 2]
family, tiers = args[0], args[1:]
HERE = CREATURES / f'rob_{family}_claude'
T = HERE / 'textures'
GF = CREATURES / 'claude_shared' / 'gutter_fill.py'
for t in tiers:
    # a paint touch (l6_head_touch.py, scripts/head_touch.json) writes <prefix>_<t>_raw_touched.png
    base = f'{prefix}_{t}_raw_touched.png' if (T / f'{prefix}_{t}_raw_touched.png').exists() else f'{prefix}_{t}_raw_graded.png'
    pairs = {'basecolor': base, 'normal': f'{prefix}_{t}_normal_1k.png',
             'metal_rough': f'{prefix}_{t}_metal_rough_1k.png',
             'region_mask': (f'{prefix}_{t}_region_mask_touched.png'
                             if (T / f'{prefix}_{t}_region_mask_touched.png').exists()
                             else f'{prefix}_{t}_region_mask.png')}
    outs = []
    for kind, name in pairs.items():
        dst = T / f'{prefix}_{t}_final_{kind}.png'
        if kind == 'basecolor':
            # the grade and the paint touch change only centre-covered texels, while chart-border texels that a
            # bilinear lookup reads kept the compose step's pad: re-pad from the covered texels (audit F5 2026-12-12)
            im = Image.open(T / name)
            img = np.asarray(im)
            cached = HERE / 'work' / f'head1_raster{img.shape[0]}.npz'
            if cached.exists():
                cov = np.load(cached)['tri_id'] >= 0
            else:
                sys.path.insert(0, str(HERE / 'scripts'))
                import texlib  # noqa: E402
                cov = texlib.raster(np.load(HERE / 'work' / 'uv_head1.npz')['uv'], img.shape[0])[0] >= 0
            _, (py, px) = ndimage.distance_transform_edt(~cov, return_indices=True)
            Image.fromarray(img[py, px], im.mode).save(dst)
        else:
            shutil.copyfile(T / name, dst)
        outs.append(str(dst))
    subprocess.run([sys.executable, str(GF), str(HERE / 'work' / 'uv_head1.npz'), *outs, '--in-place'], check=True)
print('FINAL HEAD', family, prefix, tiers)
