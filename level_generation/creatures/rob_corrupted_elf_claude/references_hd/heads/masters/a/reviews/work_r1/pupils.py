"""Review r1: pupil centres (darkest 40 px blob inside each eye opening) in 01_front, master vs base."""
import numpy as np
from PIL import Image

ROOT = "/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_elf_claude/references_hd/heads/masters/a"

for kind in ("head", "base"):
    im = np.array(Image.open(f"{ROOT}/{kind}/01_front.png").convert("RGB")).astype(float)
    lum = im.mean(axis=2)
    for name, x0, x1 in (("img-left", 500, 650), ("img-right", 700, 850)):
        reg = lum[515:560, x0:x1]
        best = None
        for cy in range(6, reg.shape[0] - 6):
            for cx in range(6, reg.shape[1] - 6):
                v = reg[cy - 5:cy + 6, cx - 5:cx + 6].mean()
                if best is None or v < best[0]:
                    best = (v, cx + x0, cy + 515)
        print(f"{kind} {name} pupil ~ x={best[1]} y={best[2]} (lum {best[0]:.0f})")
