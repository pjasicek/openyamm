#!/usr/bin/env python3
"""Tilt statistics of normal maps inside the UV islands: p50/p90 of |xy| and the fine-band (DoG 1-4 px at 1K) energy.
Usage: normal_stats.py <coverage png or npy fid> <normal.png>..."""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage
cov_src = sys.argv[1]
fid = np.load(cov_src) if cov_src.endswith('.npy') else np.asarray(Image.open(cov_src).convert('L')) > 0
cov = fid > 0
for p in sys.argv[2:]:
    n = np.asarray(Image.open(p).convert('RGB').resize((1024, 1024), Image.LANCZOS)).astype(float) / 127.5 - 1
    c = np.asarray(Image.fromarray(cov.astype(np.uint8) * 255).resize((1024, 1024), Image.NEAREST)) > 0
    c = ndimage.binary_erosion(c, iterations=3)
    t = np.hypot(n[..., 0], n[..., 1])
    band = np.hypot(*(ndimage.gaussian_filter(n[..., k], 1) - ndimage.gaussian_filter(n[..., k], 4) for k in (0, 1)))
    print('%-60s tilt p50 %.3f p90 %.3f  fine band rms %.3f' % (p.split('/')[-1], np.median(t[c]), np.percentile(t[c], 90),
                                                               np.sqrt((band[c] ** 2).mean())))
