#!/usr/bin/env python3
"""Binding scale from silhouette area: native fly-frame area (5972 px, D20 at 1.34 units/px, the Xeen witch calibration)
against the model's front silhouette over Standing (work/front_area.npz)."""
import numpy as np
from PIL import Image, ImageDraw
from pathlib import Path
d = np.load(Path(__file__).resolve().parents[1] / 'work/front_area.npz')['tris']
R = 2000                                       # px per metre
areas, heights, widths = [], [], []
for fr in d:
    im = Image.new('L', (4000, 2400), 0); dr = ImageDraw.Draw(im)
    for t in fr:
        dr.polygon([(float(x) * R + 2000, 2200 - float(z) * R) for x, z in t], fill=255)
    a = np.asarray(im) > 0; areas.append(a.sum() / R / R)
    ys, xs = np.nonzero(a); heights.append((ys.max() - ys.min()) / R); widths.append((xs.max() - xs.min()) / R)
A = float(np.mean(areas)); native = 5972 * 1.34 ** 2   # D20 mon frames 0-7 mean alpha area
print('model area m2', round(A, 4), 'height m', round(float(np.mean(heights)), 3), 'width m', round(float(np.mean(widths)), 3))
print('SCALE by area', round((native / A) ** 0.5, 1), '| by width', round(191 * 1.34 / np.mean(widths), 1),
      '| by height', round(84 * 1.34 / np.mean(heights), 1))
