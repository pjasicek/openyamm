"""Edge fringe brightness and interior holes per master, versus the base."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ref = Path(sys.argv[1])
base = Path(sys.argv[2])


def stats(p):
    im = np.asarray(Image.open(p).convert("RGBA")).astype(np.int32)
    a = im[..., 3]
    m = a > 127
    ring = ndimage.binary_dilation(m, iterations=6) & ~m & (a > 8)
    lum = im[..., :3].mean(axis=2)
    bright = int((ring & (lum > 170)).sum())
    holes = ndimage.binary_fill_holes(m) & ~m
    lab, n = ndimage.label(holes)
    sizes = sorted([int(s) for s in ndimage.sum(holes, lab, range(1, n + 1))], reverse=True)[:4] if n else []
    objs = ndimage.find_objects(lab)
    boxes = []
    if n:
        order = np.argsort(ndimage.sum(holes, lab, range(1, n + 1)))[::-1][:2]
        for i in order:
            sl = objs[i]
            boxes.append(f"x{sl[1].start}-{sl[1].stop} y{sl[0].start}-{sl[0].stop}")
    return f"ring {int(ring.sum())} bright {bright} ring_mean_lum {lum[ring].mean() if ring.any() else 0:.0f} holes {sizes} {boxes}"


for v in ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]:
    print("base", v, stats(base / v))
    for sub in ["", "tier_b", "tier_c"]:
        print("  ", sub or "A", stats((ref / sub / v) if sub else ref / v))
