"""Review r1: locate dark iris/pupil blobs and mouth line in the front views (master and base)."""
import numpy as np
from PIL import Image

ROOT = "/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_elf_claude/references_hd/heads/masters/a"

for kind in ("head", "base"):
    im = np.array(Image.open(f"{ROOT}/{kind}/01_front.png").convert("RGB")).astype(float)
    lum = im.mean(axis=2)
    for name, x0, x1 in (("his right eye (image left)", 480, 640), ("his left eye (image right)", 680, 860)):
        reg = lum[490:580, x0:x1]
        thr = np.percentile(reg, 3)
        ys, xs = np.nonzero(reg <= thr)
        print(f"{kind:4s} {name}: darkest 3% centroid x={xs.mean() + x0:.0f} y={ys.mean() + 490:.0f}")
    # mouth line: darkest row in the lip band, central 120 columns
    band = lum[700:820, 600:720].mean(axis=1)
    print(f"{kind:4s} mouth line y={np.argmin(band) + 700}")
    # face edge at a few heights: first/last non-hair skin pixel is hard; print luminance/hue rows instead
