#!/usr/bin/env python3
"""Lane L6: final 1K head map files of the given tiers, gutter_fill.py last on every map (TEXTURE_QUALITY_PASS.md), on
the head layout work/uv_head1.npz: textures/<prefix>_<t>_final_{basecolor,normal,metal_rough,region_mask}.png from
<prefix>_<t>_raw_graded, _normal_1k, _metal_rough_1k and _region_mask (rob_soldier_claude/scripts/finalize_head.py
per family). Their presence switches the head step of l6_build.sh on.
Usage: l6_finalize_head.py <family> [--prefix rob_head] <tier> [<tier> ...]"""
import shutil
import subprocess
import sys
from pathlib import Path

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
    pairs = {'basecolor': f'{prefix}_{t}_raw_graded.png', 'normal': f'{prefix}_{t}_normal_1k.png',
             'metal_rough': f'{prefix}_{t}_metal_rough_1k.png', 'region_mask': f'{prefix}_{t}_region_mask.png'}
    outs = []
    for kind, name in pairs.items():
        dst = T / f'{prefix}_{t}_final_{kind}.png'
        shutil.copyfile(T / name, dst)
        outs.append(str(dst))
    subprocess.run([sys.executable, str(GF), str(HERE / 'work' / 'uv_head1.npz'), *outs, '--in-place'], check=True)
print('FINAL HEAD', family, prefix, tiers)
