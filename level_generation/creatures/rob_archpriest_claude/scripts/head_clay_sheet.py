"""Clay head close-ups of one or more Body dumps (dump_blend.py npz), one row each: front, three-quarter, profile.
Parts coloured (skin orange, hair blue, eyes yellow). Args: <out png> <npz> [<npz> ...]"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import raster

out = sys.argv[1]
rows = []
for path in sys.argv[2:]:
    d = np.load(path)
    co, tri, lab = d['co'], d['tri'], d['lab']
    keep = np.isin(lab[tri], [1, 2, 3]).all(1) & (co[tri][:, :, 2].min(1) > 0.78)
    t = tri[keep]
    yup = np.stack([co[:, 0], co[:, 2], co[:, 1]], 1)
    ims = []
    for yaw, fr in ((0, (0.0, 0.93, 0.2)), (35, (-0.01, 0.93, 0.2)), (90, (-0.02, 0.93, 0.22))):
        im = raster.render(yup, t, lab[t[:, 0]], yaw=yaw, size=520, frame=fr)
        ImageDraw.Draw(im).text((6, 6), os.path.basename(path), fill=(255, 255, 255))
        ims.append(im)
    rows.append(ims)
sheet = Image.new('RGB', (520 * 3, 520 * len(rows)))
for r, ims in enumerate(rows):
    for c, im in enumerate(ims):
        sheet.paste(im, (c * 520, r * 520))
sheet.save(out)
print('SHEET', out)
