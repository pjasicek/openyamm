import numpy as np
from PIL import Image, ImageDraw

BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l1/head_bases/rob_monk_hood/'
A = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/head/'
C = A + 'tier_c/'
OUT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/reviews/heads_20261212_r2/work_r1/'


def lum(p):
    return np.array(Image.open(p).convert('L')).astype(float)


L = {n: lum(p + '01_front.png') for n, p in (('base', BASE), ('A', A), ('C', C))}
for n, img in L.items():
    pr = img[575:620, 605:655].mean(axis=1)
    nos = 575 + int(np.argmin(pr))
    pr2 = img[620:680, 600:660].mean(axis=1)
    lip = 620 + int(np.argmin(pr2))
    # nostril columns: darkest column on each side within nostril row band
    band = img[nos - 4:nos + 5, 595:665].mean(axis=0)
    lc = 595 + int(np.argmin(band[:35]))
    rc = 630 + int(np.argmin(band[35:]))
    # mouth corners: columns where lip-row darkness ends
    row = img[lip - 2:lip + 3, 540:720].mean(axis=0)
    out = [n, 'nostril row', nos, 'nostril cols', lc, rc, 'lip row', lip]
    if n != 'C':
        for ex in ((545, 600), (660, 715)):
            sub = img[475:525, ex[0]:ex[1]]
            # centroid of darkest 3%
            thr = np.percentile(sub, 3)
            yy, xx = np.where(sub <= thr)
            out += ['eye', (ex[0] + int(xx.mean()), 475 + int(yy.mean()))]
    print(*out)

# Cross-correlate C lower face vs A (y 560-730, x 540-720) for shift
a = L['A'][560:730, 540:720]
best = None
for dy in range(-15, 16):
    for dx in range(-15, 16):
        cc = L['C'][560 + dy:730 + dy, 540 + dx:720 + dx]
        aa = (a - a.mean()) / a.std()
        c2 = (cc - cc.mean()) / cc.std()
        r = (aa * c2).mean()
        if best is None or r > best[0]:
            best = (r, dx, dy)
print('C vs A lower face shift (C = A shifted by)', best)

# zooms: nose+mouth band base/A/C with row lines
box = (560, 560, 700, 680)
tiles = []
for p in (BASE, A, C):
    im = Image.open(p + '01_front.png').convert('RGB').crop(box)
    im = im.resize((im.size[0] * 4, im.size[1] * 4), Image.NEAREST)
    d = ImageDraw.Draw(im)
    for y in range(box[1], box[3], 10):
        yy = (y - box[1]) * 4
        d.line([(0, yy), (im.size[0], yy)], fill=(255, 0, 0) if y % 50 == 0 else (120, 0, 0))
        d.text((2, yy + 1), str(y), fill=(255, 255, 0))
    for x in range(box[0], box[2], 10):
        xx = (x - box[0]) * 4
        d.line([(xx, 0), (xx, 10)], fill=(0, 255, 255))
        if x % 50 == 0:
            d.line([(xx, 0), (xx, im.size[1])], fill=(0, 160, 255))
    tiles.append(im)
w, h = tiles[0].size
s = Image.new('RGB', (w * 3 + 20, h), 'white')
for i, t in enumerate(tiles):
    s.paste(t, (i * (w + 10), 0))
s.save(OUT + 'zoom_nose_mouth.png')
box = (530, 465, 730, 535)
tiles = []
for p in (BASE, A, C):
    im = Image.open(p + '01_front.png').convert('RGB').crop(box)
    im = im.resize((im.size[0] * 3, im.size[1] * 3), Image.NEAREST)
    d = ImageDraw.Draw(im)
    for y in range(box[1], box[3], 10):
        yy = (y - box[1]) * 3
        d.line([(0, yy), (im.size[0], yy)], fill=(160, 0, 0))
        d.text((2, yy + 1), str(y), fill=(255, 255, 0))
    tiles.append(im)
w, h = tiles[0].size
s = Image.new('RGB', (w, h * 3 + 20), 'white')
for i, t in enumerate(tiles):
    s.paste(t, (0, i * (h + 10)))
s.save(OUT + 'zoom_eyes.png')
