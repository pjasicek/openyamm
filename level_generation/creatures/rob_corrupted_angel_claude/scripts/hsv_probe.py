"""Print HSV clusters of a base colour texture: a coarse 2D histogram of hue (30 deg bins) by value for saturation
bands, to pick add_region classify boxes. Read only.

    hsv_probe.py <base.png> [u0,v0,u1,v1]   (UV rect in 0..1, optional)"""
import sys

import numpy as np
from PIL import Image

im = Image.open(sys.argv[1]).convert('RGB')
if len(sys.argv) > 2:
    u0, v0, u1, v1 = (float(x) for x in sys.argv[2].split(','))
    im = im.crop((int(u0 * im.width), int(v0 * im.height), int(u1 * im.width), int(v1 * im.height)))
hsv = np.asarray(im.convert('HSV'), np.float64) / 255
h, s, v = hsv[..., 0].ravel() * 360, hsv[..., 1].ravel(), hsv[..., 2].ravel()
n = h.size
for slo, shi in ((0, 0.12), (0.12, 0.25), (0.25, 0.45), (0.45, 0.7), (0.7, 1.01)):
    print(f'sat {slo:.2f}-{shi:.2f}')
    for hb in range(0, 360, 30):
        sel = (s >= slo) & (s < shi) & (h >= hb) & (h < hb + 30)
        if sel.sum() / n < 0.003:
            continue
        vv = v[sel]
        print(f'  hue {hb:3d}-{hb + 30:3d}: {sel.sum() / n * 100:5.1f} %  val p10 {np.quantile(vv, .1):.2f} '
              f'p50 {np.quantile(vv, .5):.2f} p90 {np.quantile(vv, .9):.2f}')
