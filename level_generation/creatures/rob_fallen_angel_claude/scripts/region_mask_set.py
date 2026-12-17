"""Forearm sweep: give the texels a paint edit changed (base colour before vs after differ by more than `thr` in any
channel) one region-mask value, so the repainted part (e.g. a bracer painted gold) takes the tier ramp of the region
it now belongs to (e.g. the capelet's gold ramp, the mask's G channel).
Usage: region_mask_set.py <bc before png> <bc after png> <mask in png> <mask out png> <r,g,b,a> [thr 3]"""
import sys

import numpy as np
from PIL import Image

before = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.int16)
after = np.asarray(Image.open(sys.argv[2]).convert('RGB')).astype(np.int16)
mask_im = Image.open(sys.argv[3])
mode = mask_im.mode
mask = np.asarray(mask_im.convert('RGBA')).copy()
value = np.array([int(v) for v in sys.argv[5].split(',')], np.uint8)
thr = int(sys.argv[6]) if len(sys.argv) > 6 else 3
sel = np.abs(after - before).max(2) > thr
assert mask.shape[:2] == sel.shape, (mask.shape, sel.shape)
mask[sel] = value
Image.fromarray(mask, 'RGBA').convert(mode).save(sys.argv[4])
print('MASK', sys.argv[4], 'texels set', int(sel.sum()), 'to', value.tolist(), 'mode', mode)
