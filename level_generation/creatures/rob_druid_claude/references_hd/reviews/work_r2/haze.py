import numpy as np
from PIL import Image
from pathlib import Path
from scipy import ndimage

R = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_druid_claude/references_hd")
B = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m218_claude/references_hd")
VIEWS = ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]
for t, d in (("base", B), ("A", R), ("B", R / "tier_b"), ("C", R / "tier_c")):
    for v in VIEWS:
        a = np.array(Image.open(d / v).convert("RGBA").getchannel("A")).astype(int)
        fig = a >= 128
        near = ndimage.binary_dilation(fig, iterations=6)
        far = a[~near]
        # rough halo: alpha 1..127 ring within 6px
        ring = (a > 0) & (a < 128) & near
        print(f"{t} {v:22s} far>0 {int((far > 0).sum()):6d} far>=8 {int((far >= 8).sum()):5d} far>=32 {int((far >= 32).sum()):5d}"
              f" farmax {int(far.max()):3d} ring {int(ring.sum()):6d} semi_in_fig {int(((a > 128) & (a < 250)).sum()):6d}")
