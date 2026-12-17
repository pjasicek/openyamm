from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_spider_claude/references_hd')
OUT = ROOT / 'reviews' / 'work_r1'
A = np.array(Image.open(ROOT / '00_three_quarter.png').convert('RGBA')).astype(np.float32)
C = np.array(Image.open(ROOT / 'tier_c' / '00_three_quarter.png').convert('RGBA')).astype(np.float32)
print('sizes', A.shape, C.shape)
ma = A[..., 3] >= 128
mc = C[..., 3] >= 128
print('alpha IoU A vs C: %.3f' % ((ma & mc).sum() / (ma | mc).sum()))

# abdomen region box (from inspection): x 520-830, y 190-450
x0, y0, x1, y1 = 500, 170, 860, 470
sa = ma[y0:y1, x0:x1]
sc = mc[y0:y1, x0:x1]
print('box IoU: %.3f  A only %d  C only %d' % ((sa & sc).sum() / (sa | sc).sum(), (sa & ~sc).sum(), (sc & ~sa).sum()))

# A abdomen mask: purple or saturated cream pixels (not black legs, not cream femurs is hard) -> use purple+checker
rgb = A[..., :3]
r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
purple = (b > g + 15) & (r > g + 5) & ma
# C hair: grey with low saturation, bright-ish, high local variance; approximate by grey > 70 in box
cr, cg, cb = C[..., 0], C[..., 1], C[..., 2]
grey = (np.abs(cr - cg) < 20) & (np.abs(cg - cb) < 20) & (cr > 70) & mc
canvas = np.full((y1 - y0, x1 - x0, 3), 255, np.uint8)
pa = purple[y0:y1, x0:x1]
gc = grey[y0:y1, x0:x1]
canvas[pa] = (180, 0, 200)
canvas[gc & ~pa] = (0, 170, 0)
canvas[gc & pa] = (40, 40, 40)
big = Image.fromarray(canvas).resize(((x1 - x0) * 2, (y1 - y0) * 2), Image.NEAREST)
big.save(OUT / 'tier_c_abdomen_masks.png')

# 50/50 blend on white, crop
def white(x):
    a = x[..., 3:4] / 255.0
    return x[..., :3] * a + 255 * (1 - a)

blend = (0.5 * white(A) + 0.5 * white(C)).astype(np.uint8)
Image.fromarray(blend[y0:y1, x0:x1]).resize(((x1 - x0) * 2, (y1 - y0) * 2), Image.LANCZOS).save(
    OUT / 'tier_c_abdomen_blend.png')
Image.fromarray(white(C).astype(np.uint8)[y0:y1, x0:x1]).resize(((x1 - x0) * 2, (y1 - y0) * 2),
                                                                Image.LANCZOS).save(OUT / 'tier_c_abdomen_c.png')
# outline difference full image
diff = np.full(ma.shape + (3,), 255, np.uint8)
diff[ma & mc] = (200, 200, 200)
diff[ma & ~mc] = (220, 0, 0)
diff[mc & ~ma] = (0, 0, 220)
Image.fromarray(diff).save(OUT / 'tier_c_vs_a_outline.png')
