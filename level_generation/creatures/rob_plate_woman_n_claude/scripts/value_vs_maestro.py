"""Mean luminance (sRGB 0-255) and line contrast of the figure's torso and legs (rows 25-95 % of the figure box) in
Maestro's stand frames against our viewer shots, per view. Figure mask: Maestro's alpha; ours, pixels away from the
viewer's background colour. Contrast = p90 - p10 of the luminance inside the band.
Usage (project folder): value_vs_maestro.py <maestro id> [tier a]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
MID = sys.argv[1]
T = sys.argv[2] if len(sys.argv) > 2 else 'a'
VIEWS = [('0', 'front'), ('1', 'quarter'), ('2', 'right'), ('3', 'rear'), ('4', 'back')]


def band(lum, mask):
    rows = np.flatnonzero(mask.any(1))
    top, bot = rows.min(), rows.max()
    h = bot - top
    sel = np.zeros_like(mask)
    sel[int(top + 0.25 * h):int(top + 0.95 * h)] = True
    v = lum[mask & sel]
    return v.mean(), np.percentile(v, 90) - np.percentile(v, 10)


def lum_of(rgb):
    return rgb[..., 0] * 0.2126 + rgb[..., 1] * 0.7152 + rgb[..., 2] * 0.0722


ratios = []
for vi, shot in VIEWS:
    m = np.asarray(Image.open(HERE.parent / 'rise_of_baa' / 'native' / MID / 'stand' / f'{MID}sa{vi}.png').convert('RGBA'),
                   np.float64)
    o_path = HERE / 'review' / 'shots' / f'vm_{T}_{shot}.png'
    if not o_path.exists():
        continue
    o = np.asarray(Image.open(o_path).convert('RGB'), np.float64)
    bg = np.array([0x59, 0x5c, 0x60], np.float64)      # the viewer's background (review.js); its corner has a panel
    om = (np.abs(o - bg).sum(-1) > 18)
    om[int(o.shape[0] * 0.92):] = False                  # the caption box
    lab, n = ndimage.label(om)                           # the figure: the largest blob (not the panels or the grid)
    if n:
        om = lab == (np.argmax(np.bincount(lab.ravel())[1:]) + 1)
    mm, mc = band(lum_of(m[..., :3]), m[..., 3] > 128)
    ol, oc = band(lum_of(o), om)
    ratios.append(mm / ol)
    print(f'view {vi} {shot:14s} maestro mean {mm:5.1f} p90-p10 {mc:5.1f} | ours mean {ol:5.1f} p90-p10 {oc:5.1f} | '
          f'ratio {mm / ol:.2f}')
print('mean ratio maestro/ours %.2f' % np.mean(ratios))
