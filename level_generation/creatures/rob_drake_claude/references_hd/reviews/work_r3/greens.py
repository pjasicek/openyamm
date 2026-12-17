import colorsys
import sys

import numpy as np
from PIL import Image

# greens.py img...: median HSV of green-dominant opaque pixels and of light (membrane-like) pixels
for p in sys.argv[1:]:
    a = np.array(Image.open(p).convert('RGBA')).astype(float)
    op = a[..., 3] > 200
    rgb = a[..., :3][op]
    g = rgb[(rgb[:, 1] > rgb[:, 0] + 10) & (rgb[:, 1] > rgb[:, 2] + 10)]
    light = rgb[rgb.min(axis=1) > 150]
    out = []
    for name, s in (('green', g), ('light', light)):
        if len(s) == 0:
            out.append(f'{name}: none')
            continue
        med = np.median(s, axis=0)
        h, sat, v = colorsys.rgb_to_hsv(*(med / 255))
        out.append(f'{name}: n={len(s)} ({len(s) / len(rgb):.0%}) med rgb {med.astype(int).tolist()} h{h * 360:.0f} s{sat:.2f} v{v:.2f}')
    print(p.split('/')[-3:], '|', ' | '.join(out))
