#!/usr/bin/env python3
"""Lane L6: mean paint colour (and HSV) of the LOD0 texels whose triangles are weighted mostly (> 0.5) to bones whose
names contain a given substring (e.g. Forearm, Hand, UpperArm), in one or more UV-space images. Shows whether a region
plan's ramp caught skin. Usage: l6_bone_paint.py <family> <bone substring> <image> [<image> ...]"""
import colorsys
import sys
from pathlib import Path

import numpy as np
from PIL import Image

CREATURES = Path(__file__).resolve().parents[2]
family, sub = sys.argv[1], sys.argv[2]
HERE = CREATURES / f'rob_{family}_claude'
d = np.load(HERE / 'work' / 'lod0_before.npz', allow_pickle=True)
names = list(d['joint_names'])
sel = np.array([sub.lower() in n.lower() for n in names])
tri = d['tri']
w = np.zeros(len(d['pos']))
for k in range(d['joints'].shape[1]):
    w += d['weights'][:, k] * sel[d['joints'][:, k]]
tri_sel = w[tri].mean(1) > 0.5
print(f'bones matching {sub!r}:', [n for n, s in zip(names, sel) if s][:12], 'triangles', int(tri_sel.sum()))
for image in sys.argv[3:]:
    im = np.asarray(Image.open(image).convert('RGB'), np.float32)
    r = np.load(HERE / 'work' / f'raster{im.shape[0]}.npz')
    tid = r['tri_id']
    m = (tid >= 0)
    m[m] = tri_sel[tid[m]]
    c = im[m].mean(0)
    h, s, v = colorsys.rgb_to_hsv(*(c / 255))
    print(f'{Path(image).name}: texels {int(m.sum())} mean RGB {c.round().tolist()} hue {h * 360:.0f} sat {s:.2f} '
          f'val {v:.2f}')
