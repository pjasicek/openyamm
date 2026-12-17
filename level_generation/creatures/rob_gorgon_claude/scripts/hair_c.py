#!/usr/bin/env python3
"""Tier C snake hair down to Maestro's value (coordinator 2026-12-11: "Maestro's xm1102 snake hair is dark grey-black,
ours pale silver. Take C's hair region down to Maestro's value and keep the scale sheen"). Run after compose_tier.py c,
on textures/rob_c_raw_graded.png: the hair texels (tier_regions.json C "hair": bind-pose y above HAIR_Y, saturation
below 0.2) get their low-pass value (Gaussian sigma 6 px, masked) scaled by GAIN, the detail above it (the scales'
sheen) kept at full strength; colour kept (grey). hair_value.py measured Maestro/ours 0.47 (front) and 0.41
(quarter) on the viewer shots before.
Usage (project folder): hair_c.py [gain 0.45]"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
GAIN = float(sys.argv[1]) if len(sys.argv) > 1 else 0.45
HAIR_Y = 1.3
CFG = json.load(open(HERE / 'rob.json'))
r = np.load(HERE / 'work' / 'raster2048.npz')
tri, bary = r['tri_id'], r['bary']
cov = tri >= 0
lay = np.load(HERE / CFG['layout'])
y = np.full(cov.shape, -1.0)
y[cov] = (lay['xyz'][tri[cov]] * bary[cov][:, :, None]).sum(1)[:, 1]
p = HERE / 'textures' / 'rob_c_raw_graded.png'
img = Image.open(p).convert('RGB')
col = np.asarray(img, np.float64) / 255
hsv = np.asarray(img.convert('HSV'), np.float64) / 255
S, V = hsv[..., 1], hsv[..., 2]
hair = cov & (y > HAIR_Y) & (S < 0.2)
m = hair.astype(np.float64)
lp = ndimage.gaussian_filter(V * m, 6) / np.maximum(ndimage.gaussian_filter(m, 6), 1e-6)
v_new = np.clip(lp * GAIN + (V - lp), 0.0, 1.0)
gain = np.ones_like(V)
gain[hair] = v_new[hair] / np.maximum(V[hair], 1e-6)
out = col * gain[..., None]
Image.fromarray(np.clip(out * 255, 0, 255).round().astype(np.uint8)).save(p)
print(f'hair texels {int(hair.sum())}: median value {np.median(V[hair]):.2f} -> {np.median(v_new[hair]):.2f} '
      f'(low-pass x {GAIN})')
