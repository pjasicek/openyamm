import numpy as np
from PIL import Image
from scipy import ndimage
from pathlib import Path

R = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_dwarf_claude/references_hd")
B = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m190_claude/references_hd")
VIEWS = ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]
for label, d in [("base", B), ("A", R), ("B", R / "tier_b"), ("C", R / "tier_c")]:
    for v in VIEWS:
        a = np.array(Image.open(d / v).convert("RGBA"))[..., 3]
        fig = a >= 128
        near = ndimage.binary_dilation(fig, iterations=6)
        far = (a > 0) & ~near
        inside_low = fig & (a < 250)
        ys, xs = np.where(far)
        box = (xs.min(), ys.min(), xs.max(), ys.max()) if xs.size else None
        print(label, v, "a==255", int((a == 255).sum()), "fig", int(fig.sum()), "inside<250", int(inside_low.sum()),
              "far>0", int(far.sum()), "far max", int(a[far].max()) if far.any() else 0, "far>32", int((far & (a > 32)).sum()),
              "farbox", box)
