"""Forearm fix: crop of a base colour map around one part's texels (from a tube_texmap npz), with the part's other texels
dimmed and t contour ticks (every 0.1) drawn, upscaled for viewing.
Usage: tube_uv_crop.py <bc png> <texmap npz> <part id> <out png> [scale 2]"""
import sys

import numpy as np
from PIL import Image

bc = np.asarray(Image.open(sys.argv[1]).convert('RGB')).copy()
tm = np.load(sys.argv[2])
part = int(sys.argv[3])
scale = int(sys.argv[5]) if len(sys.argv) > 5 else 2
m = tm['part'] == part
ys, xs = np.nonzero(m)
y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
crop = bc[y0:y1, x0:x1].astype(np.float64)
mm = m[y0:y1, x0:x1]
crop[~mm] *= 0.35
t = tm['t'][y0:y1, x0:x1]
tb = np.floor(np.nan_to_num(t, nan=-9) * 10)
edge = mm & ((np.abs(np.diff(tb, axis=0, prepend=tb[:1])) > 0) | (np.abs(np.diff(tb, axis=1, prepend=tb[:, :1])) > 0))
crop[edge] = (0, 255, 255)
im = Image.fromarray(crop.astype(np.uint8))
im = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
im.save(sys.argv[4])
print('CROP', sys.argv[4], 'texels', int(mm.sum()), 'box', (int(x0), int(y0), int(x1), int(y1)), im.size)
