#!/usr/bin/env python3
"""Lane L1, 2026-12-11 (coordinator item 13, dwarf C review r3): the conform kept the head band above the fit line as
drawn (its own outline) and gave the rows below it the base outline, so the hair beside the face, the back hair and
the ears step at the line. The outline below the line stays the base's; over a band of rows ABOVE the line each row
is warped horizontally so its outer edges move smoothly (smoothstep) from where they are drawn to the edges of the
first conformed row below the line. Only the outer MARGIN px on each side are moved (piecewise-linear: edge -> target
edge, edge + MARGIN fixed), so the face and the middle of the back are untouched. The previous view goes to
raw/pre_seam/<view>.

    l1_seam_blend.py <dir> <view>:<line y>[:<band>] ...
"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

MARGIN = 70


def edges(alpha_row):
    xs = np.where(alpha_row > 127)[0]
    return (int(xs[0]), int(xs[-1])) if len(xs) else None


d = Path(sys.argv[1])
for spec in sys.argv[2:]:
    parts = spec.split(":")
    v, y0 = parts[0], int(parts[1])
    band = int(parts[2]) if len(parts) > 2 else 40
    keep = d / "raw/pre_seam" / v
    keep.parent.mkdir(parents=True, exist_ok=True)
    if not keep.exists():
        shutil.copy2(d / v, keep)
    im = np.asarray(Image.open(keep).convert("RGBA")).astype(np.float32)
    out = im.copy()
    tgt = edges(im[y0 + 2, :, 3])
    xs = np.arange(im.shape[1], dtype=np.float32)
    moved = []
    for y in range(y0 - band, y0 + 2):
        e = edges(im[y, :, 3])
        if e is None or tgt is None:
            continue
        t = np.clip((y - (y0 - band)) / band, 0, 1)
        s = t * t * (3 - 2 * t)
        l_new = e[0] + s * (tgt[0] - e[0])
        r_new = e[1] + s * (tgt[1] - e[1])
        # destination x -> source x, piecewise linear with the inner part fixed
        lm, rm = e[0] + MARGIN, e[1] - MARGIN
        if rm <= lm:
            continue
        dst = np.array([0, l_new, lm, rm, r_new, im.shape[1] - 1], dtype=np.float32)
        src = np.array([0, e[0], lm, rm, e[1], im.shape[1] - 1], dtype=np.float32)
        order = np.argsort(dst)
        sx = np.interp(xs, dst[order], src[order])
        for c in range(4):
            out[y, :, c] = np.interp(sx, xs, im[y, :, c])
        moved.append((y, round(l_new - e[0], 1), round(r_new - e[1], 1)))
    Image.fromarray(out.round().clip(0, 255).astype(np.uint8)).save(d / v)
    big = max((max(abs(a), abs(b)) for _, a, b in moved), default=0)
    print(f"{v}: rows {y0 - band}-{y0 + 1} edges eased onto the conformed row {y0 + 2}, largest move {big} px")
