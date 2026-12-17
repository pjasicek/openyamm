"""Final map files of the given tiers, gutter_fill.py last on every map (TEXTURE_QUALITY_PASS.md):
textures/rob_<t>_final_{basecolor,normal,metal_rough,region_mask}.png from rob_<t>_raw_graded (or rob_<t>_fixed when
a texture edit made one), _normal, _metal_rough and _region_mask, on the family layout (rob.json "layout").
Usage (any folder): finalize_maps.py <tier> [<tier> ...]"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
CFG = json.load(open(HERE / 'rob.json'))
T = HERE / 'textures'
GF = HERE.parent / 'claude_shared' / 'gutter_fill.py'
for t in sys.argv[1:]:
    colour = f'rob_{t}_fixed.png' if (T / f'rob_{t}_fixed.png').exists() else f'rob_{t}_raw_graded.png'
    # f5_paint.py writes _fixed normal and metal/rough maps where it repaints a part (C's helmet)
    fixed = lambda name: f'{name}_fixed.png' if (T / f'{name}_fixed.png').exists() else f'{name}.png'  # noqa: E731
    pairs = {'basecolor': colour, 'normal': fixed(f'rob_{t}_normal'),
             'metal_rough': fixed(f'rob_{t}_metal_rough'), 'region_mask': f'rob_{t}_region_mask.png'}
    outs = []
    for kind, name in pairs.items():
        dst = T / f'rob_{t}_final_{kind}.png'
        shutil.copyfile(T / name, dst)
        outs.append(str(dst))
    subprocess.run([sys.executable, str(GF), str(HERE / CFG['layout']), *outs, '--in-place'], check=True)
    print('FINAL', t, colour)
