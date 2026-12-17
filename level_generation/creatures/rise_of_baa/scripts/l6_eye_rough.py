#!/usr/bin/env python3
"""Lane L6: roughness and metalness of a family's eye shells (l6_head_touch.eye_texels) in its final head metal/rough
map (glTF: G roughness, B metalness), against the rest of the head. Usage: l6_eye_rough.py <family> <tier>"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

CREATURES = Path(__file__).resolve().parents[2]
fam, tier = sys.argv[1], sys.argv[2]
src = Path(__file__).with_name('l6_head_touch.py').read_text().replace('\nmain()\n', '\n')
sys.argv = [sys.argv[0], fam, tier]
mod = {'__file__': str(Path(__file__).with_name('l6_head_touch.py')), '__name__': 'touch_mod'}
exec(compile(src, 'l6_head_touch.py', 'exec'), mod)
eye, n = mod['eye_texels'](0.04)
P = CREATURES / f'rob_{fam}_claude'
mr = np.asarray(Image.open(P / 'textures' / f'rob_head_{tier}_final_metal_rough.png').convert('RGB')).astype(float) / 255
tid = np.load(P / 'work' / 'head1_raster1024.npz')['tri_id']
rest = (tid >= 0) & ~eye
for name, m in (('eyes', eye), ('rest', rest)):
    print(f'{fam} {tier} {name}: texels {int(m.sum())} rough mean {mr[..., 1][m].mean():.3f} p10 '
          f'{np.percentile(mr[..., 1][m], 10):.3f} metal mean {mr[..., 2][m].mean():.3f}')
