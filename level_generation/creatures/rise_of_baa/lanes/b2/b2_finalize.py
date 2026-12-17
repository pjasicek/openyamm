#!/usr/bin/env python3
"""Lane L6: final map files of the given paints, gutter_fill.py last on every map (TEXTURE_QUALITY_PASS.md):
textures/rob_<p>_final_{basecolor,normal,metal_rough,region_mask}.png from rob_<p>_raw_graded, _normal_1k,
_metal_rough_1k and _region_mask on the project's layout work/uv_rob1.npz.
--body-1k (l6_build.sh, only when the family has its 1K head set): the base colour drops to 1024 (Lanczos from the 2K
graded paint, then the gutter fill at 1K): CLAUDE_CREATURE_TEXTURES.md "Body base colour drops to 1K when a 1K head
set exists". Those maps are written as textures/rob_<p>_final1k_* (all four kinds), so the normal build's 2K
rob_<p>_final_* stay as they are for any other build.
Usage: l6_finalize.py [--body-1k] <family> <paint> [<paint> ...]"""
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

CREATURES = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
args = sys.argv[1:]
body_1k = '--body-1k' in args
args = [a for a in args if a != '--body-1k']
family = args[0]
HERE = CREATURES / f'rob_{family}_claude'
import os as _os, json as _json  # lane B2: layout, raster cache and AO from the texpass config
_CFG = _json.load(open(HERE / _os.environ.get('TEXPASS', 'texpass.json')))
LAYOUT = HERE / _CFG['layout']
RTAG = '_' + LAYOUT.stem
AO = HERE / _CFG.get('ao', 'textures/tp_ao_2k.png')
PFX = _CFG.get('paint_prefix', 'rob')
T = HERE / 'textures'
GF = CREATURES / 'claude_shared' / 'gutter_fill.py'
for p in args[1:]:
    pairs = {'basecolor': f'rob_{p}_raw_graded.png', 'normal': f'rob_{p}_normal_1k.png',
             'metal_rough': f'rob_{p}_metal_rough_1k.png', 'region_mask': f'rob_{p}_region_mask.png'}
    outs = []
    for kind, name in pairs.items():
        dst = T / f'rob_{p}_{"final1k" if body_1k else "final"}_{kind}.png'
        if kind == 'basecolor':
            # paint edits after the compose step (chart levelling, skin smoothing, skin match...) change only the
            # centre-covered texels; the border texels a bilinear lookup still reads kept the compose step's pad of the
            # raw paint (crimson_lord, devotee audit F5 2026-12-12). Re-pad from the covered texels at 2K first.
            img = np.asarray(Image.open(T / name).convert('RGB'))
            cov = np.load(HERE / 'work' / f'raster{img.shape[0]}{RTAG}.npz')['tri_id'] >= 0
            _, (py, px) = ndimage.distance_transform_edt(~cov, return_indices=True)
            img = Image.fromarray(img[py, px])
            if body_1k:
                img = img.resize((1024, 1024), Image.Resampling.LANCZOS)
            img.save(dst)
        else:
            shutil.copyfile(T / name, dst)
        outs.append(str(dst))
    from b2_touch import retouch
    retouch(family, p, HERE, LAYOUT)
    subprocess.run([sys.executable, str(GF), str(LAYOUT), *outs, '--in-place'], check=True)
print('FINAL', family, args[1:], 'body base colour 1K' if body_1k else '')
