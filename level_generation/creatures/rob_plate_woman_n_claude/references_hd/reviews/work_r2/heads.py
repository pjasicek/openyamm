from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_plate_woman_n_claude/references_hd')
OUT = ROOT / 'reviews' / 'work_r2'
dirs = {'A': ROOT / 'head', 'B': ROOT / 'tier_b' / 'head', 'C': ROOT / 'tier_c' / 'head'}
views = ['01_front', '02_back', '03_left', '04_right']
S = 448
sheet = Image.new('RGB', (S * 4, S * 3))
for r, (t, d) in enumerate(dirs.items()):
    for c, v in enumerate(views):
        im = Image.open(d / f'{v}.png').convert('RGBA')
        a = np.array(im)[:, :, 3]
        ys, xs = np.nonzero(a > 16)
        print(t, v, im.size, 'bbox', xs.min(), xs.max(), ys.min(), ys.max(),
              'a0 rgb>0', np.count_nonzero((a == 0) & (np.array(im)[:, :, :3].sum(2) > 0)),
              'faint(1-63)', np.count_nonzero((a > 0) & (a < 64)))
        bg = Image.new('RGBA', im.size, (128, 140, 128, 255))
        bg.alpha_composite(im)
        sheet.paste(bg.convert('RGB').resize((S, S)), (c * S, r * S))
sheet.save(OUT / 'heads_sheet.png')
