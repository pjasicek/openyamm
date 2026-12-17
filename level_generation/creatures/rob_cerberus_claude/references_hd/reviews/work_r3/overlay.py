import sys
import numpy as np
from PIL import Image

NEW = "/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_cerberus_claude/references_hd/"
BASE = "/home/pjasicek/github/OpenYAMM/level_generation/creatures/hh_hound_claude/references_hd/"
OUT = "/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_cerberus_claude/references_hd/reviews/work_r3/"
VIEWS = ["00_three_quarter", "01_front", "02_back", "03_left", "04_right"]

for v in VIEWS:
    n = np.asarray(Image.open(NEW + v + ".png").convert("RGBA")).astype(np.float32)
    b = np.asarray(Image.open(BASE + v + ".png").convert("RGBA")).astype(np.float32)
    na = n[..., 3] / 255.0
    ba = b[..., 3] / 255.0
    nm = na > 0.5
    bm = ba > 0.5
    iou = (nm & bm).sum() / max(1, (nm | bm).sum())
    semi_n = ((na > 0.02) & (na < 0.98)).sum()
    semi_b = ((ba > 0.02) & (ba < 0.98)).sum()
    ys, xs = np.nonzero(na > 0.02)
    print(v, "raw IoU %.4f" % iou, "new bbox", xs.min(), ys.min(), xs.max(), ys.max(),
          "semi new", semi_n, "semi base", semi_b, "new opaque px", nm.sum(), "base opaque px", bm.sum())
    # overlay: grey both, red base only, green new only
    o = np.full(nm.shape + (3,), 255, np.uint8)
    o[nm & bm] = (150, 150, 150)
    o[bm & ~nm] = (230, 40, 40)
    o[nm & ~bm] = (30, 180, 30)
    Image.fromarray(o).save(OUT + v + "_overlay.png")
    # composite on light grey and on magenta to show halos and faint alpha
    for name, col in (("grey", (170, 170, 170)), ("mag", (255, 0, 255))):
        bg = np.empty_like(n[..., :3])
        bg[:] = col
        c = n[..., :3] * na[..., None] + bg * (1 - na[..., None])
        Image.fromarray(c.clip(0, 255).astype(np.uint8)).save(OUT + v + "_on_" + name + ".png")
    # faint alpha map: anything > 0 shown white
    f = np.zeros(nm.shape, np.uint8)
    f[na > 0.0] = 120
    f[na > 0.5] = 255
    Image.fromarray(f).save(OUT + v + "_alpha.png")
