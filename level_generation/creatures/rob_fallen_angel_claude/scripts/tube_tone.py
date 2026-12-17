"""Forearm fix: mean base colour (and luma spread) of the forearm tube by t station against the upper arm just above
the elbow and the hand, from tube_texmap.py's npz. Usage: tube_tone.py <basecolor png> <texmap npz>"""
import sys

import numpy as np
from PIL import Image

img = np.asarray(Image.open(sys.argv[1]).convert('RGB'), np.float32)
m = np.load(sys.argv[2])
part, t, bd = m['part'], m['t'], m['bdist']
for si, side in enumerate(('R', 'L')):
    print('SIDE', side)
    for lo in np.arange(-0.5, 1.4, 0.1):
        for k, name in ((3 + si, 'inner'), (1 + si, 'tube ')):
            s = (part == k) & (t >= lo) & (t < lo + 0.1)
            if s.sum() > 200:
                c = img[s]
                lum = c @ [0.299, 0.587, 0.114]
                print(f'  t {lo:+.1f} {name} n {s.sum():6d} rgb {np.round(c.mean(0)).astype(int)} luma sd {lum.std():5.1f}')
    for lo, hi in ((0, 1), (1, 2), (2, 3), (3, 5), (5, 8)):
        s = (part == 1 + si) & (bd >= lo) & (bd < hi)
        if s.sum():
            c = img[s]
            print(f'  tube, {lo}-{hi} cm from its open edge: n {s.sum():6d} rgb {np.round(c.mean(0)).astype(int)} '
                  f'luma p10 {np.percentile(c @ [0.299, 0.587, 0.114], 10):5.1f}')
