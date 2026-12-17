import numpy as np
from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_plate_woman_n_claude/references_hd'
for p in ['01_front.png', 'tier_b/01_front.png', 'tier_c/01_front.png', 'head/01_front.png']:
    a = np.array(Image.open(f'{ROOT}/{p}').convert('RGBA'))
    al = a[..., 3]
    vals, counts = np.unique(al, return_counts=True)
    top = sorted(zip(counts, vals), reverse=True)[:6]
    # background region: alpha 0, is rgb zero?
    bg = al == 0
    print(p, 'top alpha values', [(int(v), int(c)) for c, v in top], 'bg rgb max', int(a[bg][:, :3].max()) if bg.any() else None,
          'low-alpha(1-64) px', int(((al > 0) & (al < 64)).sum()))
