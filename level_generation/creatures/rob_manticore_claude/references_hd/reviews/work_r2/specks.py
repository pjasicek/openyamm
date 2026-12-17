import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_manticore_claude/references_hd'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
for t, d in {'A': ROOT, 'B': ROOT + '/tier_b', 'C': ROOT + '/tier_c', 'W': ROOT + '/prop_wings'}.items():
    for v in VIEWS:
        try:
            a = np.array(Image.open(f'{d}/{v}.png').convert('RGBA'))
        except FileNotFoundError:
            continue
        al = a[..., 3]
        faint = int(((al > 0) & (al <= 8)).sum())
        lab, n = ndimage.label(al > 8)
        sizes = ndimage.sum(np.ones_like(al), lab, range(1, n + 1))
        main = sizes.max()
        islands = sorted([int(s) for s in sizes if s < main], reverse=True)[:5]
        mx = int(sizes[sizes < main].max()) if n > 1 else 0
        print(t, v, 'faint(1-8)=', faint, 'islands(top5)=', islands)
