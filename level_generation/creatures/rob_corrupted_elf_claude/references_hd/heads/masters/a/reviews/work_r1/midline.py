"""Review r1: facial midline in 01_front from lip corners and nostrils, master vs base."""
import numpy as np
from PIL import Image

ROOT = "/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_elf_claude/references_hd/heads/masters/a"

for kind in ("head", "base"):
    im = np.array(Image.open(f"{ROOT}/{kind}/01_front.png").convert("RGB")).astype(int)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    # lips: redder than skin (r - b large relative to g)
    redness = r - g
    band = redness[720:810, 520:820]
    thr = np.percentile(redness[600:700, 560:760], 95) + 8
    ys, xs = np.nonzero(band > thr)
    print(f"{kind} lips (r-g>{thr:.0f}): x {xs.min() + 520}-{xs.max() + 520} centre {(xs.min() + xs.max()) / 2 + 520:.0f}; "
          f"y {ys.min() + 720}-{ys.max() + 720}")
    lum = im.mean(axis=2)
    reg = lum[640:710, 580:760]
    pts = []
    for half, (a0, a1) in (("left", (0, 90)), ("right", (90, 180))):
        sub = reg[:, a0:a1]
        yy, xx = np.unravel_index(np.argmin(sub), sub.shape)
        pts.append((xx + a0 + 580, yy + 640))
    print(f"{kind} nostrils darkest px {pts}, centre x {(pts[0][0] + pts[1][0]) / 2:.0f}")
