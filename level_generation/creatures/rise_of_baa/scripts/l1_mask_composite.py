#!/usr/bin/env python3
"""Lane L1, 2026-12-11: composite a Codex region repaint back into a master inside the mask l1_mark_region.py wrote
(raw/mark_mask_<view>), grown by 2 px and feathered 1.5 px. The view keeps its own alpha, except where the mask marks
pixels the view left transparent (a part the base shows, e.g. a hood spike): there the alpha becomes the mask's. The
previous view is kept as raw/preregion/<view> on the first run, and re-runs start from it.

    l1_mask_composite.py <view.png> <edit.png> [mask.png]
"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

v, e = Path(sys.argv[1]), Path(sys.argv[2])
mp = Path(sys.argv[3]) if len(sys.argv) > 3 else v.parent / "raw" / f"mark_mask_{v.name}"
keep = v.parent / "raw/preregion" / v.name
keep.parent.mkdir(parents=True, exist_ok=True)
if not keep.exists():
    shutil.copy2(v, keep)
vi = np.asarray(Image.open(keep).convert("RGBA")).astype(np.float32)
ei = np.asarray(Image.open(e).convert("RGBA").resize((vi.shape[1], vi.shape[0]))).astype(np.float32)
mask = np.asarray(Image.open(mp).convert("L")) > 127
grown = ndimage.binary_dilation(mask, iterations=2)
w = ndimage.gaussian_filter(grown.astype(np.float32), 1.5)
w = np.maximum(w, mask.astype(np.float32))[..., None]
out = vi.copy()
out[..., :3] = vi[..., :3] * (1 - w) + ei[..., :3] * w
newa = mask & (vi[..., 3] < 128)
out[..., 3] = np.where(newa, 255.0, vi[..., 3])
mag = (ei[..., 0] > 230) & (ei[..., 1] < 40) & (ei[..., 2] > 230) & mask
Image.fromarray(out.round().clip(0, 255).astype(np.uint8)).save(v)
print(f"{v.parent.name}/{v.name}: {int(mask.sum())} px from the edit ({int(newa.sum())} newly opaque), magenta left {int(mag.sum())}")
