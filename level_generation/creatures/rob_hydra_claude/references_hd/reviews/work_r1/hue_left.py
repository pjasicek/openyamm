"""Fraction of opaque pixels per hue band; flags leftover base colours. usage: hue_left.py <img>..."""
import sys
import numpy as np
from PIL import Image

for f in sys.argv[1:]:
    im = Image.open(f).convert('RGBA')
    a = np.array(im)[..., 3] > 200
    hsv = np.array(im.convert('RGB').convert('HSV')).astype(float)
    h = hsv[..., 0] * 360 / 255
    s = hsv[..., 1] / 255
    v = hsv[..., 2] / 255
    m = a & (s > 0.3) & (v > 0.2)
    n = a.sum()
    bands = {'red/orange 0-40': (h < 40) | (h >= 340), 'yellow 40-70': (h >= 40) & (h < 70),
             'green 70-170': (h >= 70) & (h < 170), 'cyan/blue 170-260': (h >= 170) & (h < 260),
             'violet/pink 260-340': (h >= 260) & (h < 340)}
    out = ', '.join('%s %.1f%%' % (k, 100 * (m & b).sum() / n) for k, b in bands.items())
    print(f.split('creatures/')[-1], out)
