import numpy as np
from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/'
BASE = ROOT + 'rise_of_baa/work_l1/head_bases/rob_monk_hood/02_back.png'
A = ROOT + 'rob_monk_claude/references_hd/head/02_back.png'
C = ROOT + 'rob_monk_claude/references_hd/head/tier_c/02_back.png'
WORK = ROOT + 'rob_monk_claude/references_hd/reviews/heads_20261212_r2/work_r3/'

box = (420, 800, 920, 1140)
tiles = []
for p in (BASE, A, C):
    im = Image.open(p).convert('RGBA')
    bg = Image.new('RGBA', im.size, (60, 160, 60, 255))
    bg.alpha_composite(im)
    tiles.append(bg.crop(box).convert('RGB').resize((1000, 680), Image.NEAREST))
sheet = Image.new('RGB', (1000, 680 * 3))
for i, t in enumerate(tiles):
    sheet.paste(t, (0, 680 * i))
sheet.save(WORK + 'back_tips.png')

# blue-violet check: pixels where B > R in opaque C back
a = np.array(Image.open(C).convert('RGBA')).astype(int)
op = a[..., 3] > 200
bv = op & (a[..., 2] > a[..., 0]) & (a[..., 2] > 40)
ys, xs = np.nonzero(bv)
print('C back blue>red px', bv.sum(), (xs.min(), xs.max(), ys.min(), ys.max()) if len(xs) else None)
for v in ('01_front', '03_left', '04_right'):
    a = np.array(Image.open(ROOT + 'rob_monk_claude/references_hd/head/tier_c/' + v + '.png').convert('RGBA')).astype(int)
    op = a[..., 3] > 200
    bv = op & (a[..., 2] > a[..., 0] + 5) & (a[..., 2] > 40)
    print('C', v, 'blue>red px', bv.sum())
