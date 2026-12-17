"""Final map files of the given tiers and of the head mask, gutter_fill.py last on every map (TEXTURE_QUALITY_PASS.md):
textures/rob_<t>_final_{basecolor,normal,metal_rough,region_mask}.png from rob_<t>_raw_graded, _normal_1k,
_metal_rough_1k and _region_mask (body layout work/uv_rob1.npz), and textures/rob_head_final_region_mask.png
(head UVs of the base GLB, GuardHead material).
Usage (any folder): finalize_maps.py <tier> [<tier> ...]"""
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
T = HERE / 'textures'
GF = HERE.parent / 'claude_shared' / 'gutter_fill.py'
for t in sys.argv[1:]:
    pairs = {'basecolor': f'rob_{t}_raw_graded.png', 'normal': f'rob_{t}_normal_1k.png',
             'metal_rough': f'rob_{t}_metal_rough_1k.png', 'region_mask': f'rob_{t}_region_mask.png'}
    outs = []
    for kind, name in pairs.items():
        dst = T / f'rob_{t}_final_{kind}.png'
        shutil.copyfile(T / name, dst)
        outs.append(str(dst))
    subprocess.run([sys.executable, str(GF), str(HERE / 'work' / 'uv_rob1.npz'), *outs, '--in-place'], check=True)
dst = T / 'rob_head_final_region_mask.png'
shutil.copyfile(T / 'rob_head_region_mask.png', dst)
subprocess.run([sys.executable, str(GF), str(HERE / 'base' / 'mm6_gua.glb'), str(dst), '--material', 'GuardHead_A',
                '--in-place'], check=True)
print('FINAL', sys.argv[1:])
