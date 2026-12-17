#!/usr/bin/env python3
"""Lane L1, 2026-12-11: finds the integer shift (and the colour drift at it) that best maps a Codex return onto a
render over grey 128, measured on the render's opaque pixels outside a mask (the painted shells).

    l1_shift_check.py <render rgba> <id mask> <return rgb> [radius]
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

base = np.asarray(Image.open(sys.argv[1]).convert("RGBA")).astype(np.float32)
idm = np.asarray(Image.open(sys.argv[2]).convert("RGBA"))
r = np.asarray(Image.open(sys.argv[3]).convert("RGB")).astype(np.float32)
rad = int(sys.argv[4]) if len(sys.argv) > 4 else 6
a = base[..., 3:4] / 255.0
flat = base[..., :3] * a + 128.0 * (1 - a)
shell = ndimage.binary_dilation((idm[..., :3].max(-1) > 128) & (idm[..., 3] > 0), iterations=4)
m = (base[..., 3] > 250) & ~shell
m[:rad + 1] = m[-rad - 1:] = False
m[:, :rad + 1] = m[:, -rad - 1:] = False
ys, xs = np.nonzero(m)
best = None
for dy in range(-rad, rad + 1):
    for dx in range(-rad, rad + 1):
        d = np.abs(r[ys + dy, xs + dx] - flat[ys, xs]).mean()
        if best is None or d < best[0]:
            best = (d, dx, dy)
print(f"no shift {np.abs(r[ys, xs] - flat[ys, xs]).mean():.2f}; best dx {best[1]} dy {best[2]} -> {best[0]:.2f}")
