"""Mean R/G/B of a metal/rough map inside the skin texels of the head basecolor (skin: r > g > b, warm, not grey).
Args: <basecolor png> <metal_rough png>"""
import sys
import numpy as np
from PIL import Image

bc = np.asarray(Image.open(sys.argv[1]).convert('RGB').resize((1024, 1024)), dtype=float)
mr = np.asarray(Image.open(sys.argv[2]).convert('RGB').resize((1024, 1024)), dtype=float)
r, g, b = bc[..., 0], bc[..., 1], bc[..., 2]
skin = (r > g + 15) & (g > b + 10) & (r > 120)
print('skin texels', int(skin.sum()))
for i, ch in enumerate('RGB'):
    v = mr[..., i][skin]
    print(ch, 'mean %.1f p10 %.1f p90 %.1f' % (v.mean(), np.percentile(v, 10), np.percentile(v, 90)))
