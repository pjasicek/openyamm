"""Recruit B: Lab and HSV of the two face skin tones (pale peach, darker stubble) in a texture box, split at the L
Otsu threshold of broad skin texels. Usage: pale_tones.py <png> <x0> <y0> <x1> <y1>"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import l6_headlib as HL  # noqa: E402

img = np.asarray(Image.open(sys.argv[1]).convert('RGB'))
x0, y0, x1, y1 = map(int, sys.argv[2:6])
c = img[y0:y1, x0:x1]
lab = HL.rgb_to_lab(c)
h, s, v = HL.hsv(c)
broad = ((h <= 50) | (h >= 340)) & (s >= 0.08) & (v >= 0.15) & (lab[..., 0] > 15)
L = lab[..., 0][broad]
print('broad skin texels', broad.sum(), 'L p5/25/50/75/95', np.percentile(L, [5, 25, 50, 75, 95]).round(1))
hist, edges = np.histogram(L, 100, (0, 100))
best, thr = -1, 0
for i in range(1, 100):
    w0, w1 = hist[:i].sum(), hist[i:].sum()
    if w0 == 0 or w1 == 0:
        continue
    m0 = (hist[:i] * edges[:i]).sum() / w0
    m1 = (hist[i:] * edges[i:100]).sum() / w1
    var = w0 * w1 * (m0 - m1) ** 2
    if var > best:
        best, thr = var, edges[i]
print('otsu L', thr)
for name, m in (('dark', broad & (lab[..., 0] < thr)), ('pale', broad & (lab[..., 0] >= thr))):
    ch = np.hypot(lab[..., 1], lab[..., 2])[m]
    print(name, m.sum(), 'Lab median', np.median(lab[m], 0).round(1), 'chroma med', round(float(np.median(ch)), 1),
          'hue med', round(float(np.median(h[m])), 1), 'sat med', round(float(np.median(s[m])), 3),
          'val med', round(float(np.median(v[m])), 3))
