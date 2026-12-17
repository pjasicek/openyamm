#!/usr/bin/env python3
"""Meshy uploads from the gated masters (reviewers' round 2/3 notes):
- alpha >= 240 -> 255, alpha < 8 -> 0, RGB zeroed under alpha 0 (masters carry 250-254 on the figure);
- 03/04: skin graded toward 00-02 (03/04 are ~9 % brighter red): per-channel gain on skin-red pixels, fitted so the
  skin median matches 01's; the faint ripple is a high-frequency cell pattern: a light bilateral-style smoothing on
  skin pixels only (paint guidance; the normal map is never derived from these uploads);
- 03/04: the white sigil fleck on the edge-on front panel is painted out (bright near-white low-saturation pixels in
  the panel strip become the panel's median brown), so the panel edge does not get a white line.
Args: <references_hd dir> <out dir>"""
import sys, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

src, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
names = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']


def load(n):
    return np.asarray(Image.open(src / f'{n}.png').convert('RGBA')).astype(np.float32)


def skin_mask(a):
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    return (al > 200) & (r > 90) & (r > 1.8 * g) & (r > 1.8 * b)


ref = load('01_front')
ref_med = np.median(ref[skin_mask(ref)][:, :3], axis=0)
report = {'ref_skin_median_01': ref_med.round(1).tolist()}
for n in names:
    a = load(n)
    al = a[..., 3]
    al = np.where(al >= 240, 255, np.where(al < 8, 0, al))
    a[..., 3] = al
    if n in ('03_left', '04_right'):
        m = skin_mask(a)
        med = np.median(a[m][:, :3], axis=0)
        gain = ref_med / np.maximum(med, 1)
        # smooth the gain across the skin edge: grade a soft mask
        mimg = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))
        w = np.asarray(mimg).astype(np.float32)[..., None] / 255.0
        rgb = a[..., :3]
        graded = rgb * gain
        # ripple: blend 45 % of a 2.5 px blur into skin (removes the cell texture, keeps the muscle shading)
        blur = np.asarray(Image.fromarray(np.clip(graded, 0, 255).astype(np.uint8)).filter(
            ImageFilter.GaussianBlur(2.5))).astype(np.float32)
        graded = 0.55 * graded + 0.45 * blur
        a[..., :3] = rgb * (1 - w) + graded * w
        # sigil fleck on the edge-on front panel: near-white, low-saturation pixels in the lower body
        h = a.shape[0]
        ys, xs = np.nonzero(al > 0)
        y0, y1 = ys.min(), ys.max()
        rgbc = a[..., :3]
        mx, mn = rgbc.max(-1), rgbc.min(-1)
        white = (mn > 150) & (mx - mn < 40) & (al > 0)
        rows = np.zeros_like(white)
        rows[int(y0 + 0.58 * (y1 - y0)):int(y0 + 0.82 * (y1 - y0))] = True
        fleck = white & rows
        brown = (mx < 110) & (mx > 30) & (a[..., 0] > a[..., 2]) & rows & (al > 0) & ~skin_mask(a)
        fill = np.median(rgbc[brown], axis=0) if brown.any() else np.array([70, 58, 50], np.float32)
        a[..., :3][fleck] = fill
        report[n] = {'skin_median_before': med.round(1).tolist(), 'gain': gain.round(3).tolist(),
                     'fleck_pixels': int(fleck.sum()), 'fleck_fill': fill.round(1).tolist()}
    a[..., :3][a[..., 3] == 0] = 0
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA').save(out / f'{n}.png')
    b = a[..., 3]
    report.setdefault('alpha', {})[n] = {'interior_255': int((b == 255).sum()), 'partial': int(((b > 0) & (b < 255)).sum())}
json.dump(report, open(out / 'prep_report.json', 'w'), indent=1)
print(json.dumps(report, indent=1))
