"""crop.py <tier A|B|C> <view file> <x0> <y0> <x1> <y1> <out name> [scale]: base | master | overlay crop."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

R = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_druid_claude/references_hd")
B = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m218_claude/references_hd")
W = Path(__file__).resolve().parent
t, v = sys.argv[1], sys.argv[2]
x0, y0, x1, y1 = map(int, sys.argv[3:7])
name = sys.argv[7]
s = float(sys.argv[8]) if len(sys.argv) > 8 else 1.0
d = {"A": R, "B": R / "tier_b", "C": R / "tier_c"}[t]


def grey(p):
    a = np.array(Image.open(p).convert("RGBA")).astype(float)
    al = a[..., 3:4] / 255
    return Image.fromarray((a[..., :3] * al + 128 * (1 - al)).astype(np.uint8)), a[..., 3] >= 128


bi, bm = grey(B / v)
mi, mm = grey(d / v)
o = np.full(bm.shape + (3,), 255, np.uint8)
o[bm & mm] = (150, 150, 150)
o[bm & ~mm] = (230, 30, 30)
o[mm & ~bm] = (30, 60, 230)
w, h = x1 - x0, y1 - y0
out = Image.new("RGB", (w * 3 + 20, h), "white")
out.paste(bi.crop((x0, y0, x1, y1)), (0, 0))
out.paste(mi.crop((x0, y0, x1, y1)), (w + 10, 0))
out.paste(Image.fromarray(o).crop((x0, y0, x1, y1)), (2 * w + 20, 0))
if s != 1.0:
    out = out.resize((int(out.width * s), int(out.height * s)), Image.LANCZOS)
out.save(W / name)
