"""Reviewer 1: small alpha components: how many lie away from the body (> 6 px), their max alpha and total area."""
import glob

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures'
for proj in ['rob_troglodyte_claude', 'rob_crimson_lord_claude', 'rob_ancient_vampire_claude', 'rob_wraith_claude',
             'rob_gorgon_claude']:
    for p in sorted(glob.glob(f'{ROOT}/{proj}/references_hd/**/0[0-4]_*.png', recursive=True)):
        if '/raw/' in p or '/work' in p or 'base_masters' in p or '/reviews/' in p:
            continue
        al = np.asarray(Image.open(p).convert('RGBA'))[..., 3]
        lab, n = ndimage.label(al > 8)
        if n <= 1:
            continue
        sizes = ndimage.sum(np.ones_like(al), lab, range(1, n + 1))
        main = int(np.argmax(sizes)) + 1
        dist = ndimage.distance_transform_edt(lab != main)
        far = []
        for i in range(1, n + 1):
            if i == main:
                continue
            m = lab == i
            d = float(dist[m].min())
            far.append((d, int(sizes[i - 1]), int(al[m].max())))
        away = [f for f in far if f[0] > 6]
        big = [f for f in far if f[1] > 200]
        print(f"{p.split('creatures/')[1]:60s} comps {n-1:3d} away>6px {len(away):3d} "
              f"maxdist {max(f[0] for f in far):6.1f} maxA_away {max([f[2] for f in away], default=0):3d} "
              f"area_away {sum(f[1] for f in away):5d} big {[(round(b[0]), b[1]) for b in big][:4]}")
