"""crop.py <tier> <view> <y0> <y1> [x0 x1] -> crop of base|master|overlay at the same canvas rows, saved as crop_<tier>_<view>_<y0>.png"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

R = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_dwarf_claude/references_hd")
B = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m190_claude/references_hd")
W = Path(__file__).resolve().parent
tier, view, y0, y1 = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
x0, x1 = (int(sys.argv[5]), int(sys.argv[6])) if len(sys.argv) > 6 else (0, 1024)
d = {"A": R, "B": R / "tier_b", "C": R / "tier_c"}[tier]


def chk(img):
    a = img[..., 3:4].astype(float) / 255
    bg = np.full(img[..., :3].shape, 120.0)
    bg[..., 1] = 200
    return Image.fromarray((img[..., :3] * a + bg * (1 - a)).astype(np.uint8))


m = np.array(Image.open(d / view).convert("RGBA"))
b = np.array(Image.open(B / view).convert("RGBA"))
mm, bb = m[..., 3] >= 128, b[..., 3] >= 128
o = np.full(m[..., :3].shape, 255, np.uint8)
o[mm & bb] = 150
o[bb & ~mm] = (230, 30, 30)
o[mm & ~bb] = (30, 60, 230)
# master paint with base outline drawn on it
from scipy import ndimage
edge = bb & ~ndimage.binary_erosion(bb, iterations=2)
mo = np.array(chk(m))
mo[edge] = (255, 0, 255)
parts = [chk(b), chk(m), Image.fromarray(mo), Image.fromarray(o)]
w = x1 - x0
out = Image.new("RGB", (w * 4, y1 - y0), "white")
for i, p in enumerate(parts):
    out.paste(p.crop((x0, y0, x1, y1)), (i * w, 0))
out.save(W / f"crop_{tier}_{view[:2]}_{y0}.png")
print(out.size)
