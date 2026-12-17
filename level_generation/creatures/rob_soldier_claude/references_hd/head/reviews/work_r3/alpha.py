from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

HEAD = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_soldier_claude/references_hd/head')
for tier, folder in {'A': HEAD, 'B': HEAD / 'tier_b', 'C': HEAD / 'tier_c'}.items():
    for view in ['01_front', '02_back', '03_left', '04_right']:
        for kind in ['clean', 'sel']:
            p = folder / 'clean' / f'{view}.png' if kind == 'clean' else folder / f'{view}.png'
            a = np.asarray(Image.open(p).convert('RGBA'))[..., 3]
            m = a > 0
            lab, n = ndimage.label(m)
            sizes = ndimage.sum(m, lab, range(1, n + 1))
            order = np.argsort(sizes)[::-1]
            stray = [(int(sizes[i]), ndimage.find_objects(lab)[i]) for i in order[1:6]]
            strays = [(s, (sl[1].start, sl[0].start, sl[1].stop, sl[0].stop)) for s, sl in stray]
            # holes inside the main body (alpha<128 enclosed)
            main = lab == (order[0] + 1)
            filled = ndimage.binary_fill_holes(a > 127)
            holes = (filled & ~(a > 127)).sum()
            print(f'{tier} {view} {kind}: comps={n} main={int(sizes[order[0]])} strays={strays} '
                  f'nonzero_outside_main={int(m.sum() - sizes[order[0]])} max_stray_alpha='
                  f'{int(a[m & ~main].max()) if (m & ~main).any() else 0} holes={int(holes)}')
