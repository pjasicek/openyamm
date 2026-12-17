#!/usr/bin/env python3
"""Lane L6: value/saturation histogram of a family's eye-shell texels (l6_head_touch.eye_texels) in a head texture.
Usage: l6_sclera_hist.py <family> <tier> [texture name]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

CREATURES = Path(__file__).resolve().parents[2]
fam, tier = sys.argv[1], sys.argv[2]
name = sys.argv[3] if len(sys.argv) > 3 else f'rob_head_{tier}_raw_graded.png'
src = Path(__file__).with_name('l6_head_touch.py').read_text().replace('\nmain()\n', '\n')
sys.argv = [sys.argv[0], fam, tier]
mod = {'__file__': str(Path(__file__).with_name('l6_head_touch.py')), '__name__': 'touch_mod'}
exec(compile(src, 'l6_head_touch.py', 'exec'), mod)
eye, n = mod['eye_texels'](0.04)
col = np.asarray(Image.open(CREATURES / f'rob_{fam}_claude' / 'textures' / name).convert('RGB')).astype(np.float64) / 255
mx, mn = col.max(-1), col.min(-1)
sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
print(fam, tier, 'eye texels', int(eye.sum()))
for slo, shi in [(0, .12), (.12, .2), (.2, .3), (.3, .45), (.45, 1.01)]:
    row = []
    for vlo in np.arange(0, 1.0, 0.1):
        s = eye & (sat >= slo) & (sat < shi) & (mx >= vlo) & (mx < vlo + 0.1)
        row.append(int(s.sum()))
    print(f'sat {slo:.2f}-{shi:.2f}: ' + ' '.join(f'{r:5d}' for r in row))
for vmin in (0.45, 0.55, 0.65):
    s = eye & (sat < 0.25) & (mx >= vmin)
    if s.any():
        m = col[s].mean(0)
        print(f'sat<0.25 & v>={vmin}: {int(s.sum())} texels, mean value {mx[s].mean():.3f}, mean rgb {(m * 255).round().tolist()}')
