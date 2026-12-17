#!/usr/bin/env python3
"""T -> R phase, lane B1: where a head_touch <sel> lies in 3D: texel count per shell, and 3D position quantiles
(x, |x|, y, z) of the selected texels, plus a histogram of |x| in 1 cm bins. For checking that a colour selection
(e.g. the titan A's red) is the helmet dome and not the crest.
Usage: t2r_head_sel_probe.py <family> <tier> '<sel json>'"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
fam, tier, spec = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
sys.argv = [sys.argv[0], fam, tier]
import l6_head_touch as HT  # noqa: E402

col = HT.tier_paint(tier)
m = HT.select(spec, col)
xyz, sl, _ = HT.texel_xyz()
print('selected', int(m.sum()))
for c in np.unique(sl[m]):
    print(f'  shell {c}: {int((m & (sl == c)).sum())}')
p = xyz[m]
for name, v in (('x', p[:, 0]), ('|x|', np.abs(p[:, 0])), ('y', p[:, 1]), ('z', p[:, 2])):
    print(f'{name:4s} p5 {np.percentile(v, 5):+.3f} p25 {np.percentile(v, 25):+.3f} p50 {np.percentile(v, 50):+.3f} '
          f'p75 {np.percentile(v, 75):+.3f} p95 {np.percentile(v, 95):+.3f}')
h, e = np.histogram(np.abs(p[:, 0]), bins=np.arange(0, 0.15, 0.01))
print('|x| cm bins:', ' '.join(f'{int(a * 100)}:{n}' for a, n in zip(e[:-1], h)))
h, e = np.histogram(p[:, 1], bins=np.arange(1.45, 1.80, 0.02))
print('y 2cm bins:', ' '.join(f'{a:.2f}:{n}' for a, n in zip(e[:-1], h)))
