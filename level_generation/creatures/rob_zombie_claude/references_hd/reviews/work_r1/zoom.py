import numpy as np
from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_zombie_claude/references_hd/'
OUT = ROOT + 'reviews/work_r1/'
BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_claude/references_hd/'

# far weak alpha maxima
for n in ['00_three_quarter.png', 'part_shirt/00_three_quarter.png']:
    a = np.array(Image.open(ROOT + n).convert('RGBA'))[..., 3]
    core = a > 128
    ys, xs = np.where(core)
    m = np.zeros_like(core)
    m[max(0, ys.min() - 25):ys.max() + 25, max(0, xs.min() - 25):xs.max() + 25] = True
    far = a[~m]
    print(n, 'far max alpha', int(far.max()) if far.size else 0, 'far >8:', int((far > 8).sum()))


def pair(view, box, tag, scale=2):
    ims = []
    for src in (BASE, ROOT):
        im = Image.open(src + view).convert('RGBA').crop(box)
        g = Image.new('RGBA', im.size, (255, 0, 255, 255))
        g.alpha_composite(im)
        g = g.convert('RGB').resize((im.width * scale, im.height * scale), Image.NEAREST)
        ims.append(g)
    w = Image.new('RGB', (ims[0].width * 2 + 10, ims[0].height), (0, 0, 0))
    w.paste(ims[0], (0, 0))
    w.paste(ims[1], (ims[0].width + 10, 0))
    w.save(OUT + 'zoom_' + tag + '.png')


pair('01_front.png', (380, 110, 640, 300), '01_head')
pair('02_back.png', (380, 40, 640, 260), '02_head')
pair('03_left.png', (360, 20, 660, 240), '03_head')
pair('04_right.png', (380, 20, 680, 250), '04_head')
pair('00_three_quarter.png', (360, 0, 660, 260), '00_head')
pair('01_front.png', (560, 1000, 800, 1450), '01_boot', 1)
pair('02_back.png', (200, 1000, 450, 1460), '02_boot', 1)
pair('03_left.png', (360, 1000, 680, 1480), '03_boot', 1)
pair('04_right.png', (380, 1000, 720, 1480), '04_boot', 1)
pair('00_three_quarter.png', (520, 1000, 860, 1500), '00_boot', 1)
