"""Feather colour statistics (orange-brown saturated texels): hue, saturation, value percentiles. Args: <png> [...]"""
import sys
import numpy as np
from PIL import Image
for f in sys.argv[1:]:
    im = Image.open(f).convert('RGBA'); a = np.asarray(im)[..., 3]
    hsv = np.asarray(im.convert('RGB').convert('HSV')).astype(float)
    h, s, v = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255, hsv[..., 2] / 255
    m = (a > 128) & (h > 5) & (h < 45) & (s > 0.25) & (v > 0.15)
    print(f.split('/')[-1], 'n', int(m.sum()), 'hue p50 %.1f' % np.median(h[m]), 'sat p25/50/75 %.2f %.2f %.2f' % tuple(np.percentile(s[m], [25, 50, 75])),
          'val p10/50/90 %.2f %.2f %.2f' % tuple(np.percentile(v[m], [10, 50, 90])))
