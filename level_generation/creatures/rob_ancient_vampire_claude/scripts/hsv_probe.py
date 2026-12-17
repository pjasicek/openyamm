#!/usr/bin/env python3
"""Colour clusters of a tier's graded paint, for the region plan: k-means (k) on HSV-ish features over covered texels,
printing share, mean HSV, mean bind-pose height and |x|. Usage: hsv_probe.py <tier> [k 7]"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.cluster.vq import kmeans2

HERE = Path(__file__).resolve().parents[1]
t = sys.argv[1]
k = int(sys.argv[2]) if len(sys.argv) > 2 else 7
CFG = json.load(open(HERE / 'rob.json'))
r = np.load(HERE / 'work' / 'raster2048.npz')
tri_id, bary = r['tri_id'], r['bary']
cov = tri_id >= 0
lay = np.load(HERE / CFG['layout'])
pos = (lay['xyz'][tri_id[cov]] * bary[cov][:, :, None]).sum(1)
col = np.asarray(Image.open(HERE / 'textures' / f'rob_{t}_raw_graded.png').convert('RGB'))
hsv = np.asarray(Image.fromarray(col).convert('HSV'), np.float64)[cov] / 255
h = hsv[:, 0] * 2 * np.pi
feat = np.stack([np.cos(h) * hsv[:, 1], np.sin(h) * hsv[:, 1], hsv[:, 2]], 1)
rng = np.random.default_rng(0)
sub = rng.choice(len(feat), 60000, replace=False)
cent, _ = kmeans2(feat[sub], k, seed=1, minit='++')
lab = np.argmin(((feat[:, None, :] - cent[None]) ** 2).sum(-1), 1)
print('height range', pos[:, 1].min().round(3), pos[:, 1].max().round(3))
for c in np.argsort(-np.bincount(lab, minlength=k)):
    m = lab == c
    hh = np.degrees(np.arctan2(feat[m, 1], feat[m, 0])) % 360
    print(f'cluster {c}: share {100 * m.mean():5.1f}% hue p10/50/90 {np.percentile(hh, 10):5.0f}/{np.median(hh):5.0f}/{np.percentile(hh, 90):5.0f} '
          f'sat {np.median(hsv[m, 1]):.2f} val p10/50/90 {np.percentile(hsv[m, 2], 10):.2f}/{np.median(hsv[m, 2]):.2f}/{np.percentile(hsv[m, 2], 90):.2f} '
          f'y p10/50/90 {np.percentile(pos[m, 1], 10):.2f}/{np.median(pos[m, 1]):.2f}/{np.percentile(pos[m, 1], 90):.2f}')
