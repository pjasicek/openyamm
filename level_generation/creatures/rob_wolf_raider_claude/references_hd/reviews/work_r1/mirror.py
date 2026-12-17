import os
import numpy as np
from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_wolf_raider_claude/references_hd'
WORK = os.path.join(ROOT, 'reviews', 'work_r1')


def load(n):
    return np.array(Image.open(os.path.join(ROOT, n + '.png')).convert('RGBA'))


l = load('03_left')[:, ::-1]
r = load('04_right')


def crop(a):
    m = a[:, :, 3] > 128
    ys, xs = np.nonzero(m)
    return Image.fromarray(a[ys.min():ys.max() + 1, xs.min():xs.max() + 1])


cl = crop(l)
cr = crop(r)
size = (800, 800)
cl = cl.resize(size)
cr = cr.resize(size)
al = np.array(cl)[:, :, 3] > 128
ar = np.array(cr)[:, :, 3] > 128
print('IoU mirrored 03 vs 04 (bbox-normalised):', (al & ar).sum() / (al | ar).sum())
side = Image.new('RGBA', (1600, 800), (255, 255, 255, 255))
side.alpha_composite(cl, (0, 0))
side.alpha_composite(cr, (800, 0))
side.convert('RGB').save(os.path.join(WORK, 'mirror03_vs_04.png'))
