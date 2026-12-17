#!/usr/bin/env python3
"""Scale a master's figure to a target bbox height and put its floor at a target row, centred, same canvas.

    rescale_view.py <in.png> <out.png> <target height px> <target floor y>

A uniform downscale (Lanczos on premultiplied colour) plus a shift; RGB zeroed under alpha 0.
"""
import sys

import numpy as np
from PIL import Image

src, out = sys.argv[1], sys.argv[2]
th, floor = int(sys.argv[3]), int(sys.argv[4])
im = Image.open(src).convert("RGBA")
a = np.array(im)
ys, xs = np.nonzero(a[..., 3] > 128)
s = th / (ys.max() - ys.min() + 1)
pre = a.astype(np.float32)
pre[..., :3] *= pre[..., 3:4] / 255.0
small = [Image.fromarray(pre[..., c]).resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
         for c in range(4)]
sm = np.stack([np.array(c) for c in small], -1)
alpha = np.clip(sm[..., 3], 0, 255)
rgb = np.where(alpha[..., None] > 0, sm[..., :3] * 255.0 / np.maximum(alpha[..., None], 1e-6), 0)
small = np.dstack([np.clip(rgb, 0, 255), alpha]).astype(np.uint8)
canvas = np.zeros_like(a)
cx = (xs.min() + xs.max()) / 2 * s
fy = ys.max() * s
ox, oy = round(im.width / 2 - cx), round(floor - fy)
h, w = small.shape[:2]
canvas[max(0, oy):oy + h, max(0, ox):ox + w] = small[max(0, -oy):canvas.shape[0] - oy, max(0, -ox):canvas.shape[1] - ox]
canvas[canvas[..., 3] == 0, :3] = 0
Image.fromarray(canvas).save(out)
print(f"{out}: scale {s:.3f}, offset ({ox}, {oy})")
