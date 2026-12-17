import sys
import numpy as np
from PIL import Image, ImageFilter

HD = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_outlaw_claude/references_hd/'
OUT = HD + 'nocloak_reviews/work_r2/'

# usage: edgecrop.py view x0 y0 x1 y1 scale name thresh
v = sys.argv[1]
box = tuple(int(x) for x in sys.argv[2:6])
scale = float(sys.argv[6])
name = sys.argv[7]
thresh = int(sys.argv[8]) if len(sys.argv) > 8 else 40


def on_grey(path):
    im = Image.open(path).convert('RGBA')
    bg = Image.new('RGBA', im.size, (120, 120, 120, 255))
    bg.alpha_composite(im)
    return bg.convert('RGB')


base = on_grey(HD + 'nocloak_base/' + v + '.png')
e = np.array(base.convert('L').filter(ImageFilter.GaussianBlur(1)).filter(ImageFilter.FIND_EDGES))
mask = e > thresh
panels = []
for t in ('nocloak_a', 'nocloak_b'):
    arr = np.array(on_grey(HD + t + '/' + v + '.png')).copy()
    arr[mask] = (arr[mask] * 0.3 + np.array([0, 255, 0]) * 0.7).astype(np.uint8)
    panels.append(Image.fromarray(arr))
w = int((box[2] - box[0]) * scale)
h = int((box[3] - box[1]) * scale)
sheet = Image.new('RGB', (w * 2 + 6, h), (255, 0, 255))
for i, p in enumerate(panels):
    sheet.paste(p.crop(box).resize((w, h), Image.LANCZOS), (i * (w + 6), 0))
sheet.save(OUT + name + '.png')
print(sheet.size)
