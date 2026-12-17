#!/usr/bin/env python3
"""Skin value check (coordinator 2026-12-11: the whole-figure value check misses pale arms). In Maestro's stand frame
(view 0, front) and our viewer shot review/shots/vm_<t>_front.png: skin pixels (hue 5-45 deg, saturation 0.12-0.8,
value 0.2-1) inside the figure, split by height in the figure box: face (rows 4-16 %) and arms/hands (rows 22-62 %,
columns outside the middle 24 % of the figure width; pale pixels too: value > 0.55, saturation < 0.35). Prints median sRGB and mean luminance (Rec. 709 on sRGB 0-255)
of each, and the ratios arms/face and ours/Maestro.
Usage (project folder): skin_measure.py <tier> <maestro set>"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
ROB = HERE.parent / 'rise_of_baa'
tier, mset = sys.argv[1:3]


def measure(rgb, fig):
    ys, xs = np.nonzero(fig)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    h, w = y1 - y0, x1 - x0
    hsv = np.asarray(Image.fromarray(rgb).convert('HSV'), np.float64) / 255
    hue = hsv[..., 0] * 360
    skin = fig & (hue >= 5) & (hue <= 45) & (hsv[..., 1] >= 0.12) & (hsv[..., 1] <= 0.8) & (hsv[..., 2] >= 0.2)
    yy, xx = np.mgrid[:rgb.shape[0], :rgb.shape[1]]
    fy = (yy - y0) / h
    fx = (xx - x0) / w
    face = skin & (fy > 0.04) & (fy < 0.16) & (np.abs(fx - 0.5) < 0.2)
    pale = fig & (hsv[..., 2] > 0.55) & (hsv[..., 1] < 0.35) & ((hue <= 50) | (hsv[..., 1] < 0.1))
    arms = (skin | pale) & (fy > 0.22) & (fy < 0.62) & (np.abs(fx - 0.5) > 0.12)
    out = {}
    for k, m in (('face', face), ('arms', arms)):
        px = rgb[m].astype(np.float64)
        lum = px @ np.array([0.2126, 0.7152, 0.0722]) if len(px) else np.array([np.nan])
        out[k] = (int(m.sum()), np.median(px, 0).round().astype(int).tolist() if len(px) else None, float(lum.mean()))
    return out


m = np.asarray(Image.open(ROB / 'native' / mset / 'stand' / f'{mset}sa0.png').convert('RGBA'))
mres = measure(np.ascontiguousarray(m[..., :3]), m[..., 3] > 128)
o = np.asarray(Image.open(HERE / 'review' / 'shots' / f'vm_{tier}_front.png').convert('RGB'))
bg = np.median(np.r_[o[:20].reshape(-1, 3), o[:, :20].reshape(-1, 3)], 0)
ores = measure(o, np.abs(o.astype(int) - bg).sum(-1) > 30)
for name, r in (('maestro', mres), ('ours', ores)):
    print(f'{tier} {name:8s} face n {r["face"][0]:6d} rgb {r["face"][1]} lum {r["face"][2]:.1f} | arms n {r["arms"][0]:6d} '
          f'rgb {r["arms"][1]} lum {r["arms"][2]:.1f} | arms/face {r["arms"][2] / r["face"][2]:.2f}')
print(f'{tier} ours/maestro: face {ores["face"][2] / mres["face"][2]:.2f} arms {ores["arms"][2] / mres["arms"][2]:.2f}')
