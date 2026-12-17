#!/usr/bin/env python3
"""Tier-B texels that render white in the shipped model but are blue in Meshy's own paint (the pasted griffin), and
which of them the emblem pass left alone (not emblem, not kept). Prints the connected groups (UV bbox, size) and
writes a marked map. Usage: find_pasted.py <dbg dir> <out png>"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

d = Path(sys.argv[1])
R = np.asarray(Image.open(d / 'rendered_before_b.png').convert('RGB')).astype(float) / 255
S = R.shape[0]
raw = np.asarray(Image.open('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_soldier_claude/meshy/'
                            'retexture_body_b_v1/texture_urls_0_base_color.png').convert('RGB')
                 .resize((S, S), Image.LANCZOS)).astype(float) / 255
dbg = np.asarray(Image.open(d / 'debug_b.png').convert('RGB'))
e = np.all(dbg == (255, 255, 0), -1)
keep = np.all(dbg == (0, 255, 255), -1)
rebuild = np.all(dbg == (255, 0, 0), -1)
mx, mn = R.max(-1), R.min(-1)
white = (mx > 0.6) & ((mx - mn) / np.maximum(mx, 1e-4) < 0.3)
rmx, rmn = raw.max(-1), raw.min(-1)
rawblue = (raw[..., 2] > raw[..., 0] + 0.15) & ((rmx - rmn) / np.maximum(rmx, 1e-4) > 0.4)
pasted = white & rawblue
left = pasted & ~e & ~keep & ~rebuild
lab, n = ndimage.label(ndimage.binary_dilation(left, iterations=2))
sizes = np.bincount(lab[left])
order = np.argsort(sizes)[::-1]
print('pasted', int(pasted.sum()), 'left alone', int(left.sum()))
for k in order[:15]:
    if k == 0 or sizes[k] < 20:
        continue
    ys, xs = np.nonzero((lab == k) & left)
    print('group %d texels %d u %.4f-%.4f v %.4f-%.4f' % (k, sizes[k], xs.min() / S, xs.max() / S, ys.min() / S,
                                                          ys.max() / S))
vis = (R * 255).astype(np.uint8).copy()
vis[left] = (255, 0, 255)
Image.fromarray(vis).save(sys.argv[2])
