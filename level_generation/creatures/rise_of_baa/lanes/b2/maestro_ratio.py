"""Lane B2: per-channel linear colour ratio between two of Maestro's tier sets for one class of pixels, to make a
colour-only tier's ramps from tier A's (b2_tier_ramps.py "ratio" rules). Pixels: opaque pixels of the stand frame a
views 0-4 (native/<set>/stand/<set>sa<v>.png) inside an HSV box (hue degrees, sat, val 0..1), then a luminance
quantile band [qlo, qhi] of those (the same band on both sets, so a lighter tier's fur still compares with A's fur).
Prints each set's linear mean as sRGB hex and the ratio other/base.
Usage: maestro_ratio.py <base set> <other set> <name>=hlo,hhi,slo,shi,vlo,vhi,qlo,qhi [...]   (hue range may wrap)"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

NATIVE = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native')


def lin(v):
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)


def hexs(c):
    s = np.where(c <= 0.0031308, c * 12.92, 1.055 * np.clip(c, 0, 1) ** (1 / 2.4) - 0.055)
    return '#' + ''.join(f'{int(round(x * 255)):02x}' for x in s)


def pixels(xm):
    out = []
    for v in range(5):
        p = NATIVE / xm / 'stand' / f'{xm}sa{v}.png'
        if p.exists():
            a = np.asarray(Image.open(p).convert('RGBA'), np.float64) / 255
            out.append(a[a[..., 3] > 0.9][:, :3])
    rgb = np.concatenate(out)
    hsv = np.asarray(Image.fromarray((rgb[None] * 255).round().astype(np.uint8)).convert('HSV'), np.float64)[0] / 255
    return rgb, hsv


def mean(xm, box):
    hlo, hhi, slo, shi, vlo, vhi, qlo, qhi = box
    rgb, hsv = pixels(xm)
    h = hsv[:, 0] * 360
    hue = (h >= hlo) & (h <= hhi) if hlo <= hhi else (h >= hlo) | (h <= hhi)
    sel = hue & (hsv[:, 1] >= slo) & (hsv[:, 1] <= shi) & (hsv[:, 2] >= vlo) & (hsv[:, 2] <= vhi)
    L = lin(rgb[sel])
    lum = L @ np.array([0.2126, 0.7152, 0.0722])
    lo, hi = np.quantile(lum, [qlo, qhi])
    band = (lum >= lo) & (lum <= hi)
    return L[band].mean(0), int(band.sum())


base, other = sys.argv[1:3]
for spec in sys.argv[3:]:
    name, vals = spec.split('=', 1)
    box = [float(x) for x in vals.split(',')]
    a, na = mean(base, box)
    b, nb = mean(other, box)
    ratio = b / np.maximum(a, 1e-5)
    print(f'{name}: {base} {hexs(a)} ({na} px)  {other} {hexs(b)} ({nb} px)  ratio '
          f'[{ratio[0]:.3f}, {ratio[1]:.3f}, {ratio[2]:.3f}]')
