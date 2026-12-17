import numpy as np
from PIL import Image
from scipy.signal import find_peaks

HEAD = "/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_soldier_claude/references_hd/head/tier_c/clean"
OUT = "/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_soldier_claude/references_hd/head/reviews/work_r2"
# strips (x ranges) near the seams between views: front edges, side front/back parts, back edges
STRIPS = {
    "01_front": [("front L edge", 360, 420), ("front R edge", 840, 900)],
    "02_back": [("back L edge", 350, 410), ("back R edge", 845, 905)],
    "03_left": [("left front", 420, 520), ("left back", 880, 960)],
    "04_right": [("right back", 360, 440), ("right front", 760, 840)],
}
for view, strips in STRIPS.items():
    im = np.array(Image.open(f"{HEAD}/{view}.png").convert("RGBA")).astype(float)
    lum = im[..., :3].mean(-1)
    for name, x0, x1 in strips:
        prof = lum[450:1110, x0:x1].mean(1)
        a = im[450:1110, x0:x1, 3].mean(1)
        prof[a < 128] = prof.max()
        pk, _ = find_peaks(-prof, distance=18, prominence=8)
        print(f"{view:9s} {name:13s} gaps y: {[int(p + 450) for p in pk]}")
