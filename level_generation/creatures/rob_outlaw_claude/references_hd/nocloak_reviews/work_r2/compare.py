import sys
import numpy as np
from PIL import Image, ImageFilter

HD = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_outlaw_claude/references_hd/'
OUT = HD + 'nocloak_reviews/work_r2/'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']


def on_grey(path):
    im = Image.open(path).convert('RGBA')
    bg = Image.new('RGBA', im.size, (120, 120, 120, 255))
    bg.alpha_composite(im)
    return bg.convert('RGB')


def edges(img):
    g = img.convert('L').filter(ImageFilter.FIND_EDGES)
    return np.array(g)


for v in VIEWS:
    base = on_grey(HD + 'nocloak_base/' + v + '.png')
    a = on_grey(HD + 'nocloak_a/' + v + '.png')
    b = on_grey(HD + 'nocloak_b/' + v + '.png')
    e = edges(base)
    mask = e > 40
    outs = []
    for m in (a, b):
        arr = np.array(m).copy()
        arr[mask] = [0, 255, 0]
        outs.append(Image.fromarray(arr))
    # side by side base | A | B | A+edges | B+edges
    w, h = base.size
    sheet = Image.new('RGB', (w * 5, h), (120, 120, 120))
    for i, im in enumerate([base, a, b, outs[0], outs[1]]):
        sheet.paste(im, (i * w, 0))
    sheet.save(OUT + 'cmp_' + v + '.png')
