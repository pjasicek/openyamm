#!/usr/bin/env python3
"""Lane L1, 2026-12-11 (coordinator item 4, brute goblin reviews): the green skin is painted cracked and pebbled
(stone-like); the base goblin's skin is smooth. In a skin mask (olive hue: g > 0.86 r, g > b + 12, saturation 0.12-0.6; the leather is redder)
the fine texture is toned down: out = low-pass + KEEP x (original - low-pass), low-pass a Gaussian of SIGMA px taken
over skin pixels only (normalised), so shading, muscle forms and edges stay and the cracks and pebbles fade. The mask
is softened 1.5 px. Originals in raw/pre_skin_smooth/.

    l1_goblin_skin.py <dir> <view> ...
"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

SIGMA, KEEP = 3.5, 0.3
d = Path(sys.argv[1])
for v in sys.argv[2:]:
    keep = d / "raw/pre_skin_smooth" / v
    keep.parent.mkdir(parents=True, exist_ok=True)
    if not keep.exists():
        shutil.copy2(d / v, keep)
    im = np.asarray(Image.open(keep).convert("RGBA")).astype(np.float32)
    rgb = im[..., :3]
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mx, mn = rgb.max(2), rgb.min(2)
    sat = (mx - mn) / np.maximum(mx, 1)
    skin = (im[..., 3] > 200) & (g > 0.86 * r) & (g > b + 12) & (sat > 0.12) & (sat < 0.6) & (mx > 30)
    skin = ndimage.binary_opening(skin, iterations=1)
    w = ndimage.gaussian_filter(skin.astype(np.float32), SIGMA)
    low = np.dstack([ndimage.gaussian_filter(rgb[..., c] * skin, SIGMA) for c in range(3)]) / np.maximum(w, 1e-3)[..., None]
    sm = low + KEEP * (rgb - low)
    m = ndimage.gaussian_filter(skin.astype(np.float32), 1.5)[..., None]
    out = im.copy()
    out[..., :3] = rgb * (1 - m) + sm * m
    Image.fromarray(out.round().clip(0, 255).astype(np.uint8)).save(d / v)
    print(f"{d.name}/{v}: {int(skin.sum())} skin px smoothed (sigma {SIGMA}, keep {KEEP})")
