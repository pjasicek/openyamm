import numpy as np
from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/'
WORK = ROOT + 'reviews/heads_20261212_r2/work_r3/'


def mean(path, box):
    a = np.array(Image.open(path).convert('RGBA')).astype(float)
    x0, y0, x1, y1 = box
    c = a[y0:y1, x0:x1]
    m = c[..., 3] > 200
    lum = c[..., :3].mean(axis=2)
    m &= lum > 15
    v = c[..., :3][m]
    return v.mean(axis=0).round(), np.median(v, axis=0), m.sum()


# body hood: top band, and lower band near hood bottom, outside the void
for t, sub in (('A', ''), ('C', 'tier_c/')):
    print(t, 'body hood top  ', mean(ROOT + sub + '01_front.png', (470, 25, 560, 75)))
    print(t, 'body hood mid L', mean(ROOT + sub + '01_front.png', (430, 120, 455, 220)))
    print(t, 'body hood mid R', mean(ROOT + sub + '01_front.png', (570, 120, 595, 220)))
    hp = ROOT + 'head/' + sub
    print(t, 'head front top ', mean(hp + '01_front.png', (520, 150, 740, 300)))
    print(t, 'head front mid ', mean(hp + '01_front.png', (380, 600, 440, 800)))
    print(t, 'head front low ', mean(hp + '01_front.png', (350, 820, 430, 900)))
    print(t, 'head back top  ', mean(hp + '02_back.png', (520, 150, 740, 300)))
    print(t, 'head back low  ', mean(hp + '02_back.png', (400, 750, 850, 850)))
    print(t, 'head left top  ', mean(hp + '03_left.png', (600, 200, 850, 300)))
    print(t, 'head right top ', mean(hp + '04_right.png', (400, 200, 650, 300)))
    print(t, 'head left low  ', mean(hp + '03_left.png', (600, 800, 850, 860)))
    print(t, 'head right low ', mean(hp + '04_right.png', (400, 800, 650, 860)))
    # face mean skin (cheeks)
    print(t, 'face cheek L   ', mean(hp + '01_front.png', (535, 545, 575, 585)))
    print(t, 'face cheek R   ', mean(hp + '01_front.png', (680, 545, 720, 585)))
    print(t, 'face forehead  ', mean(hp + '01_front.png', (590, 455, 670, 470)))

# body master head crop for C, upscaled
for t, sub in (('A', ''), ('C', 'tier_c/')):
    im = Image.open(ROOT + sub + '01_front.png').convert('RGBA')
    bg = Image.new('RGBA', im.size, (60, 60, 60, 255))
    bg.alpha_composite(im)
    bg.crop((400, 0, 640, 300)).convert('RGB').resize((480, 600), Image.LANCZOS).save(WORK + 'body_hood_%s.png' % t)
