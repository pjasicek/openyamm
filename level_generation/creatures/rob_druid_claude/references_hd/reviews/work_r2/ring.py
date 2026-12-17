import numpy as np
from PIL import Image
from pathlib import Path
from scipy import ndimage

R = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_druid_claude/references_hd")
B = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m218_claude/references_hd")
W = Path(__file__).resolve().parent
VIEWS = ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]
for t, d in (("base", B), ("A", R), ("B", R / "tier_b"), ("C", R / "tier_c")):
    for v in VIEWS:
        img = np.array(Image.open(d / v).convert("RGBA")).astype(float)
        a = img[..., 3]
        fig = a >= 128
        ring = (a > 0) & (a < 128)
        far = ring & ~ndimage.binary_dilation(fig, iterations=2)
        lum = img[..., :3].mean(axis=2)
        # alpha-weighted visible energy of the outer ring (what shows over a dark background)
        energy = float((lum[far] * a[far] / 255).sum() / 1000)
        print(f"{t} {v:22s} ring {int(ring.sum()):6d} beyond2px {int(far.sum()):6d} mean_a {a[far].mean() if far.any() else 0:5.1f}"
              f" mean_lum {lum[far].mean() if far.any() else 0:5.1f} energy_k {energy:7.1f}")
img = np.array(Image.open(R / "tier_b" / "03_left.png").convert("RGBA")).astype(float)
al = img[..., 3:4] / 255
Image.fromarray((img[..., :3] * al).astype(np.uint8)).crop((350, 0, 750, 500)).save(W / "b03_on_black_head.png")
