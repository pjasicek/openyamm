"""Where texels of a colour class sit on the body: 3D bounds and centroid of texels inside a pixel box whose luma is
below a threshold. Usage: paint_probe.py <basecolor png> <posmap npz> <x0> <y0> <x1> <y1> <max luma 0-1>"""
import sys

import numpy as np
from PIL import Image

img = np.asarray(Image.open(sys.argv[1]).convert('RGB'), np.float32) / 255
pos = np.load(sys.argv[2])['pos']
x0, y0, x1, y1 = map(int, sys.argv[3:7])
lim = float(sys.argv[7])
c = img[y0:y1, x0:x1]
p = pos[y0:y1, x0:x1]
luma = c @ np.array([0.299, 0.587, 0.114])
m = (luma < lim) & np.isfinite(p[..., 0])
q = p[m]
print('texels', int(m.sum()), 'mean rgb', (c[m].mean(0) * 255).round(), 'centroid', q.mean(0).round(3),
      'min', q.min(0).round(3), 'max', q.max(0).round(3))
