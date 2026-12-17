#!/usr/bin/env python3
"""Where the wing tips sit in the body atlas: faces in the top band of each wing (Blender coords, imp faces -Y),
their UV clusters, and the median linear luminance of base colour / AO bakes there. Writes a crop sheet with the
tip faces outlined. Usage: wingtip.py [top fraction, default 0.12]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

N = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_imp_claude/n')
D = np.load(N / 'work/uv_v4_uv.npz')
co, tri, UV, head, zone = D['co'], D['tri'], D['UV'], D['head'], D['zone']
fc = co[tri].mean(1)
top = float(sys.argv[1]) if len(sys.argv) > 1 else 0.12
z0, z1 = fc[:, 2].min(), fc[:, 2].max()


def lum_of(p, size):
    g = np.asarray(Image.open(p).convert('RGB').resize((size, size))).astype(float) / 255
    lin = np.where(g <= 0.04045, g / 12.92, ((g + 0.055) / 1.055) ** 2.4)
    return lin @ np.array([0.2126, 0.7152, 0.0722])


S = 2048
base = lum_of(N / 'textures/imp_basecolor.png', S)
r9 = lum_of(N / 'work/before_polish/textures/imp_basecolor.png', S)
aow = lum_of(N / 'polish/ao_wide_body.png', S)
im = Image.open(N / 'textures/imp_basecolor.png').convert('RGB').resize((S, S))
d = ImageDraw.Draw(im)
for side, sgn in (('R', -1), ('L', 1)):
    m = (fc[:, 2] > z1 - top * (z1 - z0)) & (sgn * fc[:, 0] > 0.3) & ~head
    print(side, 'faces', int(m.sum()), 'zones', np.bincount(zone[m], minlength=5).tolist())
    for f in np.nonzero(m)[0]:
        pts = [(u * S, (1 - v) * S) for u, v in UV[f]]
        d.polygon(pts, outline=(0, 255, 0))
    uv = UV[m].mean(1)
    px = np.clip((uv[:, 0] * S).astype(int), 0, S - 1); py = np.clip(((1 - uv[:, 1]) * S).astype(int), 0, S - 1)
    print('  uv box %.3f %.3f %.3f %.3f' % (uv[:, 0].min(), 1 - uv[:, 1].max(), uv[:, 0].max(), 1 - uv[:, 1].min()))
    print('  base med %.4f  p10 %.4f  r9 med %.4f p10 %.4f  ao_wide med %.3f p10 %.3f' % (
        np.median(base[py, px]), np.percentile(base[py, px], 10), np.median(r9[py, px]),
        np.percentile(r9[py, px], 10), np.median(aow[py, px]), np.percentile(aow[py, px], 10)))
im.resize((1024, 1024)).save(N / 'polish/look/wingtip_uv.png')
