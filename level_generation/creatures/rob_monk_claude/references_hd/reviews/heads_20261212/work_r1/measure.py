import numpy as np
from PIL import Image, ImageDraw

BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l1/head_bases/rob_monk_hood/'
A = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/head/'
C = A + 'tier_c/'
OUT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/reviews/heads_20261212/work_r1/'


def lum(p):
    return np.array(Image.open(p).convert('L')).astype(float)


def profile(img, x0, x1, y0, y1):
    return img[y0:y1, x0:x1].mean(axis=1)


for name, p in (('base', BASE), ('A', A), ('C', C)):
    L = lum(p + '01_front.png')
    # mouth: darkest row in x 605..655, y 610..680
    pr = profile(L, 605, 655, 610, 680)
    print(name, 'mouth darkest row', 610 + int(np.argmin(pr)), 'min', round(pr.min(), 1))
    # eyes: darkest row in eye columns
    for ex in ((550, 590), (670, 710)):
        pr = profile(L, ex[0], ex[1], 470, 530)
        sub = L[470:530, ex[0]:ex[1]]
        yy, xx = np.unravel_index(np.argmin(sub), sub.shape)
        print('   eye cols', ex, 'darkest row', 470 + int(np.argmin(pr)), 'darkest px', (ex[0] + xx, 470 + yy))
    # nose: brightest-to-dark transition below nose tip: darkest row nostrils x 600..660, y 570..620
    pr = profile(L, 605, 655, 570, 620)
    print('   nostril darkest row', 570 + int(np.argmin(pr)))

# zoom crops of mouth and eyes, side by side with guide lines
for tag, box in (('mouth', (580, 600, 680, 680)), ('eyes', (530, 460, 730, 540)), ('nose', (590, 540, 670, 620))):
    tiles = []
    for p in (BASE, A, C):
        im = Image.open(p + '01_front.png').convert('RGB').crop(box)
        im = im.resize((im.size[0] * 5, im.size[1] * 5), Image.NEAREST)
        d = ImageDraw.Draw(im)
        for y in range(box[1], box[3], 10):
            yy = (y - box[1]) * 5
            d.line([(0, yy), (im.size[0], yy)], fill=(255, 0, 0) if y % 50 == 0 else (90, 0, 0))
            d.text((2, yy + 1), str(y), fill=(255, 255, 0))
        tiles.append(im)
    w, h = tiles[0].size
    s = Image.new('RGB', (w * 3 + 20, h), 'white')
    for i, t in enumerate(tiles):
        s.paste(t, (i * (w + 10), 0))
    s.save(OUT + f'zoom_{tag}.png')
