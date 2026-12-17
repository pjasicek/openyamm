import numpy as np
from PIL import Image, ImageFilter

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/'
BASE = ROOT + 'rise_of_baa/work_l1/head_bases/rob_monk_hood/'
SETS = {'A': ROOT + 'rob_monk_claude/references_hd/head/',
        'C': ROOT + 'rob_monk_claude/references_hd/head/tier_c/'}
WORK = ROOT + 'rob_monk_claude/references_hd/reviews/heads_20261212_r2/work_r3/'

bim = Image.open(BASE + '01_front.png').convert('RGBA')
b = np.array(bim).astype(float)
ba = b[..., 3]
bed = np.array(bim.convert('L').filter(ImageFilter.FIND_EDGES)).astype(float)
bed[ba < 128] = 0
c = np.array(Image.open(SETS['C'] + '01_front.png').convert('RGBA')).astype(float)
a = np.array(Image.open(SETS['A'] + '01_front.png').convert('RGBA')).astype(float)

for s, img in (('A', a), ('C', c)):
    o = img[..., :3].astype(np.uint8).copy()
    o[bed > 20] = (0, 255, 0)
    Image.fromarray(o).crop((420, 380, 840, 820)).resize((840, 880), Image.NEAREST).save(WORK + 'brim_%s.png' % s)
# base alone, contrast stretched
g = b[..., :3].mean(axis=2)
g = np.clip((g - 60) * 2.0, 0, 255).astype(np.uint8)
Image.fromarray(g).crop((420, 380, 840, 820)).resize((840, 880), Image.NEAREST).save(WORK + 'brim_base.png')

# gold piping positions per row in C
for row in range(420, 860, 20):
    r, gg, bb = c[row, :, 0], c[row, :, 1], c[row, :, 2]
    pm = (r > 210) & (gg > 170) & (bb < 120)
    xs = np.nonzero(pm)[0]
    pl = xs[xs < 625]
    pr = xs[xs >= 625]
    e = np.nonzero(bed[row, 380:880] > 20)[0] + 380
    print(row, 'pipeL', (pl.min(), pl.max()) if len(pl) else None,
          'pipeR', (pr.min(), pr.max()) if len(pr) else None, 'base edges', list(e))
