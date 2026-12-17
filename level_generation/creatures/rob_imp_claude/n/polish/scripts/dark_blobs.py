#!/usr/bin/env python3
"""Compact dark blobs in the imp body base colour next to the membrane (dark blots Meshy painted into the wing skin):
lists them and writes a crop sheet. Usage: dark_blobs.py [base png]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

N = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_imp_claude/n')
base = Path(sys.argv[1]) if len(sys.argv) > 1 else N / 'textures/imp_basecolor.png'
g = np.asarray(Image.open(base).convert('RGB')).astype(float) / 255
lin = np.where(g <= 0.04045, g / 12.92, ((g + 0.055) / 1.055) ** 2.4)
L = lin @ np.array([0.2126, 0.7152, 0.0722])
mask = np.asarray(Image.open(N / 'textures/imp_region_mask.png').convert('RGBA'))
print('mask', mask.shape, [int(mask[..., k].max()) for k in range(4)])
mg = np.asarray(Image.fromarray(mask[..., 1]).resize(L.shape[::-1], Image.BILINEAR)) > 128
cov = np.load(N / 'work/imp_fid.npy') > 0
med = float(np.median(L[mg & cov]))
near = ndimage.binary_dilation(mg, iterations=12)
dark = cov & near & ~mg & (L < 0.35 * med)
lab, n = ndimage.label(dark)
rows = []
for k, sl in enumerate(ndimage.find_objects(lab), 1):
    blob = lab[sl] == k
    area = int(blob.sum())
    if 150 < area < 20000 and area > 0.25 * blob.size:
        ring = ndimage.binary_dilation(lab == k, iterations=4)[sl] & ~blob & cov[sl]
        share = float(mg[sl][ring].mean()) if ring.any() else 0
        cy, cx = ndimage.center_of_mass(blob)
        rows.append((share, area, sl[1].start + cx, sl[0].start + cy))
rows.sort(reverse=True)
print('membrane median', round(med, 4))
for r in rows[:20]:
    print(f'share {r[0]:.2f} area {r[1]} at x {r[2]:.0f} y {r[3]:.0f}  (uv {r[2] / L.shape[1]:.3f}, {r[3] / L.shape[0]:.3f})')
im = Image.open(base).convert('RGB')
d = ImageDraw.Draw(im)
for share, area, x, y in rows[:20]:
    d.ellipse((x - 30, y - 30, x + 30, y + 30), outline=(0, 255, 0) if share > 0.5 else (255, 255, 0), width=4)
im.resize((1024, 1024)).save(N / 'polish/look/dark_blobs.png')
