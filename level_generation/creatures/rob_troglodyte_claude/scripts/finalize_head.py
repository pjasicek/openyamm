"""Final head map files per tier, gutter_fill.py last on every map (TEXTURE_QUALITY_PASS.md), on the head layout
work/uv_head_keep.npz: textures/rob_head_<t>_final_{basecolor,normal,metal_rough,region_mask}.png from
rob_head_<t>_raw_graded, _normal_1k, _metal_rough_1k and _region_mask.
Usage (any folder): finalize_head.py <tier> [<tier> ...]"""
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
T = HERE / 'textures'
GF = HERE.parent / 'claude_shared' / 'gutter_fill.py'
for t in sys.argv[1:]:
    pairs = {'basecolor': f'rob_head_{t}_raw_graded.png', 'normal': f'rob_head_{t}_normal_1k.png',
             'metal_rough': f'rob_head_{t}_metal_rough_1k.png', 'region_mask': f'rob_head_{t}_region_mask.png'}
    outs = []
    for kind, name in pairs.items():
        dst = T / f'rob_head_{t}_final_{kind}.png'
        shutil.copyfile(T / name, dst)
        outs.append(str(dst))
    subprocess.run([sys.executable, str(GF), str(HERE / 'work' / 'uv_head_keep.npz'), *outs, '--in-place'], check=True)
print('FINAL HEAD', sys.argv[1:])
