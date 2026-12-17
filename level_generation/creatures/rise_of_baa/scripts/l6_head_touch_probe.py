#!/usr/bin/env python3
"""Lane L6: probe for the head paint touches. Devotee: where on the skin ramp the head skin texels sit, and the
paint's own colour there. Eyes: the sclera (low-saturation, light texels of the eye parts) value per family.
Usage: l6_head_touch_probe.py skin <family> <tier> <channel> | sclera <family> <tier> <part> [<part> ...]"""
import colorsys
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

CREATURES = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(CREATURES / 'claude_shared'))
import region_variants as RV  # noqa: E402

mode, fam, t = sys.argv[1:4]
P = CREATURES / f'rob_{fam}_claude'
T = P / 'textures'
col = np.asarray(Image.open(T / f'rob_head_{t}_raw_graded.png').convert('RGB')).astype(np.float64) / 255
if mode == 'skin':
    ch = int(sys.argv[4])
    mask = np.asarray(Image.open(T / f'rob_head_{t}_region_mask.png')).astype(np.float64)[..., ch] / 255
    ramp = json.load(open(T / f'rob_{t}_ramps.json'))['ramps'][ch]
    lo, hi = ramp['range']
    lum = RV.luminance(col)
    pos = np.clip((lum - lo) / (hi - lo), 0, 1)
    sk = mask > 0.5
    for a, b in [(0, .5), (.5, .75), (.75, .85), (.85, .93), (.93, 1.01)]:
        s = sk & (pos >= a) & (pos < b)
        if not s.any():
            continue
        m = col[s].mean(0)
        h, sa, v = colorsys.rgb_to_hsv(*m)
        print(f'pos {a:.2f}-{b:.2f}: texels {int(s.sum())} ({100 * s.sum() / sk.sum():.1f} %) paint '
              f'{(m * 255).round().tolist()} hue {h * 360:.0f} sat {sa:.2f}')
else:
    parts = [int(x) for x in sys.argv[4:]]
    uvd = np.load(P / 'work' / 'uv_head1.npz', allow_pickle=True)
    tid = np.load(P / 'work' / 'head1_raster1024.npz')['tri_id']
    eye = np.isin(uvd['part'], parts)
    m = tid >= 0
    m[m] = eye[tid[m]]
    mx, mn = col.max(-1), col.min(-1)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    print('eye texels', int(m.sum()), 'value p10/50/90', np.percentile(mx[m], [10, 50, 90]).round(3) if m.any() else '-',
          'sat p10/50/90', np.percentile(sat[m], [10, 50, 90]).round(3) if m.any() else '-')
    scl = m & (sat < 0.3) & (mx > np.percentile(mx[m], 70))
    lab_l = 116 * np.cbrt(np.clip(RV.luminance(col), 0.008856, None)) - 16
    print(f'{fam} {t} eye texels {int(m.sum())} sclera {int(scl.sum())} value mean {mx[scl].mean():.3f} '
          f'p90 {np.percentile(mx[scl], 90):.3f} L mean {lab_l[scl].mean():.1f} p90 {np.percentile(lab_l[scl], 90):.1f}')
