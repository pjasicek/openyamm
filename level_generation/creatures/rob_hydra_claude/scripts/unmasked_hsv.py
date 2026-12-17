"""Read only: HSV histogram of a base atlas's texels outside region channel 0 (mask below 0.3), plus an image of only
those texels (the rest grey), to choose add_region.py classify boxes.

    unmasked_hsv.py <base.png> <mask_rgb.png> <out.png> [channels to treat as masked, default 0]"""
import sys

import numpy as np
from PIL import Image

base = Image.open(sys.argv[1]).convert('RGB')
mask = Image.open(sys.argv[2]).convert('RGB').resize(base.size, Image.NEAREST)
chans = [int(c) for c in sys.argv[4].split(',')] if len(sys.argv) > 4 else [0]
b = np.asarray(base)
m = np.asarray(mask).astype(float) / 255
masked = np.zeros(b.shape[:2], bool)
for c in chans:
    masked |= m[..., c] > 0.3
hsv = np.asarray(base.convert('HSV')).astype(float) / 255
h, s, v = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
free = ~masked
print(f'unmasked {free.mean() * 100:.1f} % of atlas')
for hl in range(0, 360, 20):
    for sl, sh in ((0, 0.15), (0.15, 0.35), (0.35, 0.6), (0.6, 1.01)):
        for vl, vh in ((0, 0.35), (0.35, 0.65), (0.65, 1.01)):
            sel = free & (h >= hl) & (h < hl + 20) & (s >= sl) & (s < sh) & (v >= vl) & (v < vh)
            n = sel.sum()
            if n > free.sum() * 0.005:
                c = b[sel].mean(0)
                print(f'hue {hl:3d}-{hl + 20:3d} sat {sl:.2f}-{sh:.2f} val {vl:.2f}-{vh:.2f}: '
                      f'{n / free.sum() * 100:5.1f} %  mean #{int(c[0]):02x}{int(c[1]):02x}{int(c[2]):02x}')
out = np.where(free[..., None], b, 90).astype(np.uint8)
Image.fromarray(out).resize((1024, 1024)).save(sys.argv[3])
