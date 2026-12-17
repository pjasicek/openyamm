import colorsys
import numpy as np
from PIL import Image, ImageDraw

BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l1/head_bases/rob_monk_hood/'
A = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/head/'
C = A + 'tier_c/'
OUT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/reviews/heads_20261212_r2/work_r1/'

b = np.array(Image.open(BASE + '01_front.png').convert('RGB')).astype(float)
bl = b.mean(axis=2)
c = np.array(Image.open(C + '01_front.png').convert('RGB')).astype(float)
mx = c.max(axis=2)
mn = c.min(axis=2)
sat = (mx - mn) / np.maximum(mx, 1)
# face-like in C: low saturation (blindfold, skin is moderately saturated though)
print('row  base_mask_L  base_mask_R  | C lowsat L  R | C gold L R')
for y in range(430, 600, 10):
    row = bl[y, 430:830]
    mask = np.where(row > 165)[0]
    bL = 430 + mask[0] if len(mask) else -1
    bR = 430 + mask[-1] if len(mask) else -1
    # C: pixels that are not saturated orange/red hood: sat < 0.55
    s = sat[y, 430:830]
    v = mx[y, 430:830]
    nonhood = np.where((s < 0.55) & (v > 60))[0]
    cL = 430 + nonhood[0] if len(nonhood) else -1
    cR = 430 + nonhood[-1] if len(nonhood) else -1
    # gold piping: R>200,G>150,B<90 and G/R > 0.7
    r, g, bb = c[y, 430:830, 0], c[y, 430:830, 1], c[y, 430:830, 2]
    gold = np.where((r > 190) & (g / np.maximum(r, 1) > 0.72) & (bb < 110))[0]
    gl = [430 + x for x in gold]
    print(y, bL, bR, '|', cL, cR, '|', (gl[:1], gl[-1:]) if gl else None)

# zoom of top opening
box = (470, 410, 780, 580)
tiles = []
for p in (BASE, A, C):
    im = Image.open(p + '01_front.png').convert('RGB').crop(box)
    im = im.resize((im.size[0] * 3, im.size[1] * 3), Image.NEAREST)
    d = ImageDraw.Draw(im)
    for y in range(box[1], box[3], 10):
        yy = (y - box[1]) * 3
        d.line([(0, yy), (12 if y % 50 else im.size[0], yy)], fill=(255, 0, 0))
        if y % 50 == 0:
            d.text((2, yy + 1), str(y), fill=(255, 255, 0))
    for x in range(box[0], box[2], 10):
        xx = (x - box[0]) * 3
        d.line([(xx, 0), (xx, 12 if x % 50 else im.size[1])], fill=(0, 200, 255))
        if x % 50 == 0:
            d.text((xx + 2, im.size[1] - 12), str(x), fill=(0, 255, 255))
    tiles.append(im)
w, h = tiles[0].size
s = Image.new('RGB', (w, h * 3 + 20), 'white')
for i, t in enumerate(tiles):
    s.paste(t, (0, i * (h + 10)))
s.save(OUT + 'zoom_brim.png')
