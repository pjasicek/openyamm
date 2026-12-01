#!/usr/bin/env python3
"""Binding scale from silhouette area (playbook flyers; xeen_hand_claude/scripts/front_area_px.py): the native idle
frames' alpha area (070.mon and 064.mon 0-7, at 1.34 world units per px, the Xeen witch calibration) against the
model's rest-pose front silhouette (work/uv3d.npz triangles projected on x, z). Prints both sprites' scales."""
import numpy as np
from PIL import Image, ImageDraw
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
xyz = np.load(ROOT / 'work/uv3d.npz')['xyz']
R = 2000
im = Image.new('L', (2400, 2000), 0); dr = ImageDraw.Draw(im)
for t in xyz:
    dr.polygon([(float(p[0]) * R + 1200, 1800 - float(p[2]) * R) for p in t], fill=255)
a = np.asarray(im) > 0; A = a.sum() / R / R
ys, xs = np.nonzero(a); H = (ys.max() - ys.min()) / R; W = (xs.max() - xs.min()) / R
print(f'MODEL front area {A:.4f} m2, width {W:.3f} m, height {H:.3f} m')
for img in ('70', '64'):
    areas, ws, hs = [], [], []
    for i in range(8):
        al = np.asarray(Image.open(ROOT / 'native' / f'x{img}_mon_{i:04d}.png').convert('RGBA'))[..., 3] > 0
        areas.append(al.sum()); yy, xx = np.nonzero(al); ws.append(xx.max() - xx.min() + 1); hs.append(yy.max() - yy.min() + 1)
    na = np.mean(areas) * 1.34 ** 2
    print(f'X{img}: area {np.mean(areas):.0f} px, width {np.mean(ws):.0f} px, height {np.mean(hs):.0f} px -> SCALE by area '
          f'{(na / A) ** 0.5:.1f}, by width {np.mean(ws) * 1.34 / W:.1f}, by height {np.mean(hs) * 1.34 / H:.1f}')
