#!/usr/bin/env python3
"""T -> R phase, lane B1: per connected shell of a family's 1K head layout (work/uv_head1.npz, welded by position):
triangle count, 3D box, texel count and the median colour / hue / saturation of each tier's head paint
(textures/rob_head_<t>_raw_graded.png), plus hue-class counts. For planning head touch-ups (l6_head_touch.py).
Optional: --y-bands to also print, per tier, the median colour in 2 cm height bands of the largest shell.
Usage: t2r_head_shell_probe.py <family> [tiers, default abc] [--y-bands]"""
import colorsys
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
CREATURES = Path(__file__).resolve().parents[2]
fam = sys.argv[1]
tiers = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith('--') else 'abc'
P = CREATURES / f'rob_{fam}_claude'
sys.argv = [sys.argv[0], fam, 'a']
import l6_head_touch as HT  # noqa: E402

xyz, sl, ext = HT.texel_xyz()
lab, d = HT.shells()
imgs = {t: np.asarray(Image.open(P / 'textures' / f'rob_head_{t}_raw_graded.png').convert('RGB')).astype(float) / 255
        for t in tiers}


def hsv(rgb):
    h, s, v = colorsys.rgb_to_hsv(*rgb)
    return h * 360, s, v


for c in np.unique(lab):
    tri = int((lab == c).sum())
    p = d['xyz'][lab == c].reshape(-1, 3)
    sel = sl == c
    line = (f'shell {c:3d} tris {tri:5d} texels {int(sel.sum()):6d} x {p[:, 0].min():+.3f}..{p[:, 0].max():+.3f} '
            f'y {p[:, 1].min():.3f}..{p[:, 1].max():.3f} z {p[:, 2].min():+.3f}..{p[:, 2].max():+.3f}')
    for t in tiers:
        if sel.sum():
            med = np.median(imgs[t][sel], 0)
            h, s, v = hsv(med)
            line += f' | {t} rgb {np.round(med * 255).astype(int).tolist()} h{h:.0f} s{s:.2f} v{v:.2f}'
    print(line)

if '--y-bands' in sys.argv or '--y-bands' in sys.argv[0:]:
    pass
big = int(np.argmax(np.bincount(sl[sl >= 0])))
print('largest shell', big)
for t in tiers:
    img = imgs[t]
    mx = img.max(-1)
    sat = (mx - img.min(-1)) / np.maximum(mx, 1e-6)
    hue = np.zeros(mx.shape)
    rgb = img.reshape(-1, 3)
    hh = np.array([colorsys.rgb_to_hsv(*q)[0] * 360 for q in rgb[(sl.ravel() == big)]])
    ys = xyz[..., 1][sl == big]
    zs = xyz[..., 2][sl == big]
    ss = sat[sl == big]
    print(f'tier {t}: 2 cm bands of shell {big} (median rgb; share red h<20|>340 s>.35, gold 30-62 s>.35, '
          f'blue-violet 215-300 s>.3, front z>0 share)')
    for y0 in np.arange(np.floor(ys.min() * 50) / 50, ys.max(), 0.02):
        b = (ys >= y0) & (ys < y0 + 0.02)
        if b.sum() < 20:
            continue
        med = np.median(rgb[sl.ravel() == big][b], 0)
        red = ((hh[b] < 20) | (hh[b] > 340)) & (ss[b] > 0.35)
        gold = (hh[b] > 30) & (hh[b] < 62) & (ss[b] > 0.35)
        blu = (hh[b] > 215) & (hh[b] < 300) & (ss[b] > 0.3)
        print(f'  y {y0:.2f} n {int(b.sum()):6d} rgb {np.round(med * 255).astype(int).tolist()} red {red.mean():.2f} '
              f'gold {gold.mean():.2f} blue {blu.mean():.2f} front {(zs[b] > 0).mean():.2f}')
