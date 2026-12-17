import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l1/head_bases/rob_monk_hood/'
A = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/head/'
C = A + 'tier_c/'
WORK = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/reviews/heads_20261212/work_r2/'

x0, y0, x1, y1, s = [int(v) for v in sys.argv[1:6]]
view = sys.argv[6] if len(sys.argv) > 6 else '01_front'
tag = sys.argv[7] if len(sys.argv) > 7 else 'zoom'
box = (x0, y0, x1, y1)
b = Image.open(BASE + view + '.png').convert('RGBA')
bg = Image.new('RGBA', b.size, (128, 128, 128, 255))
bflat = Image.alpha_composite(bg, b).convert('RGB')
e = np.array(bflat.convert('L').filter(ImageFilter.FIND_EDGES)) > 40
panels = [bflat]
for d in (A, C):
    p = Image.alpha_composite(bg, Image.open(d + view + '.png').convert('RGBA')).convert('RGB')
    arr = np.array(p)
    arr[e] = (0, 255, 0)
    panels.append(p)
    panels.append(Image.fromarray(arr))
W = (x1 - x0) * s
H = (y1 - y0) * s
sheet = Image.new('RGB', (W * len(panels), H + 14), (0, 0, 0))
dr = ImageDraw.Draw(sheet)
for i, pnl in enumerate(panels):
    c = pnl.crop(box).resize((W, H), Image.NEAREST)
    sheet.paste(c, (i * W, 14))
    for y in range(y0 - y0 % 10 + 10, y1, 10):
        yy = (y - y0) * s + 14
        dr.line([(i * W, yy), (i * W + (12 if y % 50 == 0 else 5), yy)], fill=(255, 255, 0))
        if y % 50 == 0:
            dr.text((i * W + 14, yy - 5), str(y), fill=(255, 255, 0))
    for x in range(x0 - x0 % 10 + 10, x1, 10):
        xx = i * W + (x - x0) * s
        dr.line([(xx, 14), (xx, 14 + (10 if x % 50 == 0 else 4))], fill=(0, 255, 255))
        if x % 50 == 0:
            dr.text((xx + 2, 0), str(x), fill=(0, 255, 255))
sheet.save(WORK + tag + '.png')
print(sheet.size)
