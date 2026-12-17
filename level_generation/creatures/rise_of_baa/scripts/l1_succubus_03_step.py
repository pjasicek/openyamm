#!/usr/bin/env python3
"""Lane L1, 2026-12-11 (coordinator, succubus review r1): 03_left has a hard 10 px step in the back-of-hair outline at
y ~385, where the drawn alpha meets the conformed alpha (conform_to_base --keep-above). Fix:

- the back (right) edge of the hair over ROWS is replaced by a smoothed curve (a running mean of the row edges), each
  row's outer BAND px stretched or squeezed so its edge lands on the curve (colour and alpha resampled together);
- the horizontal texture seam inside the hair at the step is softened by a vertical blur over SEAM rows near the edge.
The original goes to raw/pre_step_fix/03_left.png.

    l1_succubus_03_step.py
"""
import shutil
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d, uniform_filter1d

R = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_succubus_claude/references_hd")
ROWS = (345, 430)
BAND = 45
SEAM = (378, 393, 545, 625)    # y0, y1, x0, x1 of the texture seam's blur


def main() -> None:
    keep = R / "raw/pre_step_fix"
    keep.mkdir(parents=True, exist_ok=True)
    if not (keep / "03_left.png").exists():
        shutil.copy2(R / "03_left.png", keep / "03_left.png")
    im = np.asarray(Image.open(keep / "03_left.png").convert("RGBA")).astype(np.float32)
    a = im[..., 3] > 127
    h, w = a.shape
    ys = np.arange(ROWS[0], ROWS[1])
    edge = np.array([np.where(a[y, 450:700])[0][-1] + 450 for y in ys], np.float32)
    smooth = uniform_filter1d(uniform_filter1d(edge, 21, mode="nearest"), 11, mode="nearest")
    # keep the band ends on the drawn edge: blend the smoothed curve in and out over 10 rows
    t = np.clip(np.minimum(ys - ROWS[0], ROWS[1] - 1 - ys) / 10.0, 0, 1)
    target = edge + t * (smooth - edge)
    out = im.copy()
    x = np.arange(w, dtype=np.float32)
    for y, e, tg in zip(ys, edge, target):
        if abs(tg - e) < 0.3:
            continue
        a0 = e - BAND
        src = x.copy()
        span = (x >= a0) & (x <= max(e, tg) + 3)
        src[span] = a0 + (x[span] - a0) * (e - a0) / (tg - a0)
        for c in range(4):
            out[y, :, c] = np.interp(src, x, im[y, :, c], left=0, right=0)
    # the stretched rows leave a combed edge: blur the outer 10 px of the edge vertically (colour premultiplied)
    ex0, ex1 = int(target.min()) - 10, int(target.max()) + 6
    blk = out[ROWS[0]:ROWS[1], ex0:ex1].copy()
    pm = blk[..., :3] * blk[..., 3:4]
    pm = gaussian_filter1d(pm, 2.0, axis=0)
    al = gaussian_filter1d(blk[..., 3], 2.0, axis=0)
    blk[..., :3] = pm / np.maximum(al[..., None], 1e-3)
    blk[..., 3] = al
    out[ROWS[0]:ROWS[1], ex0:ex1] = blk
    y0, y1, x0, x1 = SEAM
    blk = out[y0 - 6:y1 + 6, x0:x1]
    bl = gaussian_filter1d(blk, 2.5, axis=0)
    wgt = np.zeros((blk.shape[0], 1, 1), np.float32)
    wgt[6:-6] = 1.0
    wgt = gaussian_filter1d(wgt, 2.0, axis=0)
    out[y0 - 6:y1 + 6, x0:x1] = blk * (1 - wgt) + bl * wgt
    out[out[..., 3] < 0.5, :3] = 0
    Image.fromarray(out.round().clip(0, 255).astype(np.uint8)).save(R / "03_left.png")
    print("03_left.png: edge moved up to", float(np.abs(target - edge).max()), "px")


main()
