import colorsys
import sys

import numpy as np
from PIL import Image

# tone.py img...: luminance percentiles, median hue/sat, share of dark px (lum < 0.6 * median), orange-glow share
for p in sys.argv[1:]:
    a = np.array(Image.open(p).convert('RGBA')).astype(float)
    rgb = a[..., :3][a[..., 3] > 200]
    lum = rgb @ np.array([0.299, 0.587, 0.114])
    med = np.median(rgb, axis=0)
    h, s, v = colorsys.rgb_to_hsv(*(med / 255))
    p10, p50, p90 = np.percentile(lum, [10, 50, 90])
    dark = (lum < 0.6 * p50).mean()
    glow = ((rgb[:, 0] > 180) & (rgb[:, 1] > 60) & (rgb[:, 2] < 90) & (rgb[:, 0] - rgb[:, 2] > 120)).mean()
    black = (lum < 45).mean()
    print('/'.join(p.split('/')[-3:]), f'med {med.astype(int).tolist()} h{h * 360:.0f} s{s:.2f} lum p10/50/90 '
          f'{p10:.0f}/{p50:.0f}/{p90:.0f} dark {dark:.0%} glow {glow:.0%} black {black:.0%}')
