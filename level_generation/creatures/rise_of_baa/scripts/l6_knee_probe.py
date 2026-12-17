#!/usr/bin/env python3
"""Lane L6: where a tier's head skin texels sit on the skin ramp, split by eye shells (l6_head_touch.eye_texels) and
by region mask weight, for the skin_ramp_knee touch. Usage: l6_knee_probe.py <family> <tier> <channel>"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

CREATURES = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(CREATURES / 'claude_shared'))
import region_variants as RV  # noqa: E402

fam, tier, ch = sys.argv[1], sys.argv[2], int(sys.argv[3])
src = Path(__file__).with_name('l6_head_touch.py').read_text()
sys.argv = [sys.argv[0], fam, tier]
mod = {'__file__': str(Path(__file__).with_name('l6_head_touch.py')), '__name__': 'touch_mod'}
exec(compile(src, 'l6_head_touch.py', 'exec'), mod)
eye, n = mod['eye_texels'](0.04)
T = CREATURES / f'rob_{fam}_claude' / 'textures'
col = np.asarray(Image.open(T / f'rob_head_{tier}_raw_graded.png').convert('RGB')).astype(np.float64) / 255
w = np.asarray(Image.open(T / f'rob_head_{tier}_region_mask.png')).astype(np.float64)[..., ch] / 255
lo, hi = json.load(open(T / f'rob_{tier}_ramps.json'))['ramps'][ch]['range']
pos = (RV.luminance(col) - lo) / (hi - lo)
print(f'{fam} {tier}: eye shell texels {int(eye.sum())} ({n} triangles)')
for name, m in (('eye shells', eye), ('rest', ~eye)):
    for wlo, whi in ((0.001, 0.5), (0.5, 1.01)):
        for plo, phi in ((0.72, 1.0), (1.0, 1.5), (1.5, 1e9)):
            s = m & (w >= wlo) & (w < whi) & (pos > plo) & (pos <= phi)
            if s.any():
                ys, xs = np.nonzero(s)
                print(f'  {name} w {wlo}-{whi} pos {plo}-{phi:g}: {int(s.sum())} texels, rgb '
                      f'{(col[s].mean(0) * 255).round().tolist()}, box x {xs.min()}-{xs.max()} y {ys.min()}-{ys.max()}')
