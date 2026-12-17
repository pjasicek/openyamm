"""Review r1: ear tip heights per view (topmost pinkish skin pixel in each ear window)."""
import numpy as np
from PIL import Image

ROOT = "/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_elf_claude/references_hd/heads/masters/a"
WINDOWS = {
    "01_front": [("img-left ear", 340, 450), ("img-right ear", 880, 1000)],
    "02_back": [("img-left ear", 260, 360), ("img-right ear", 820, 920)],
    "03_left": [("ear", 520, 720)],
    "04_right": [("ear", 560, 760)],
}

for kind in ("head", "base"):
    for view, wins in WINDOWS.items():
        im = np.array(Image.open(f"{ROOT}/{kind}/{view}.png").convert("RGBA")).astype(int)
        r, g, b, a = im[..., 0], im[..., 1], im[..., 2], im[..., 3]
        skin = (a > 200) & (r - g > 45) & (r - b > 60) & (r > 150)
        for name, x0, x1 in wins:
            sub = skin[250:700, x0:x1]
            ys, xs = np.nonzero(sub)
            if len(ys) == 0:
                print(kind, view, name, "no skin")
                continue
            # ignore isolated pixels: require rows with >= 3 skin px
            rows = [y for y in range(sub.shape[0]) if sub[y].sum() >= 3]
            top = rows[0] + 250
            xs_top = np.nonzero(sub[rows[0]])[0] + x0
            print(f"{kind} {view} {name}: tip y={top} x~{xs_top.mean():.0f}; skin x-range {xs.min() + x0}-{xs.max() + x0}")
