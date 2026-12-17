import numpy as np
from PIL import Image

W = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/reviews/heads_20261212_r2/work_r2/'
R = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/'
tiles = []
for d in (R, R + 'tier_c/'):
    for v in ('01_front', '03_left', '02_back'):
        im = Image.open(d + v + '.png').convert('RGBA')
        a = np.asarray(im)
        ys, xs = np.where(a[..., 3] > 128)
        top = ys.min()
        # head region: top 300 px of the figure
        cx = int(xs[ys < top + 300].mean())
        box = (cx - 200, top - 10, cx + 200, top + 390)
        bg = Image.new('RGBA', im.size, (0, 0, 0, 255))
        bg.alpha_composite(im)
        tiles.append(np.asarray(bg.convert('RGB').crop(box)))
row1 = np.concatenate(tiles[:3], axis=1)
row2 = np.concatenate(tiles[3:], axis=1)
Image.fromarray(np.concatenate([row1, row2], axis=0)).save(W + 'body_hoods.png')
