"""Clean one master image for a Meshy upload (reviewer notes, 2026-12-11): alpha < 16 -> 0, faint islands not connected
to the opaque core (alpha >= 128) cleared, RGB zeroed under alpha 0. Usage: clean_upload.py <in png> <out png>"""
import sys
import os
import numpy as np
from PIL import Image
from scipy import ndimage

src, out = sys.argv[1:3]
im = np.asarray(Image.open(src).convert('RGBA')).copy()
a = im[..., 3].astype(np.int32)
a[a < 16] = 0
core = a >= 128
lab, n = ndimage.label(core)
sizes = np.bincount(lab.ravel())[1:]
big_ids = np.where(sizes >= 0.01 * sizes.max())[0] + 1
lab2, _ = ndimage.label(a > 0, structure=np.ones((3, 3)))
keep_ids = np.unique(lab2[np.isin(lab, big_ids)])
keep = np.isin(lab2, keep_ids[keep_ids > 0])
cleared = int(((a > 0) & ~keep).sum())
a[~keep] = 0
rgb = im[..., :3]
rgb[a == 0] = 0
os.makedirs(os.path.dirname(out), exist_ok=True)
Image.fromarray(np.dstack([rgb, a]).astype(np.uint8)).save(out)
print('CLEAN', out, 'opaque', int((a > 0).sum()), 'cleared islands', cleared, 'core parts', len(big_ids))
