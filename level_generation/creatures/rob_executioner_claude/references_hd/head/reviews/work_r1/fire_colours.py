"""Eye core and flame colours per view, plus haze around the fire (reviewer 1)."""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HEAD = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_executioner_claude/references_hd/head')
VIEWS = ('01_front', '00_three_quarter', '03_left', '04_right')

for view in VIEWS:
    m = np.asarray(Image.open(HEAD / f'{view}.png').convert('RGBA')).astype(int)
    r, g, b = m[..., 0], m[..., 1], m[..., 2]
    hot = (m[..., 3] == 255) & (r > 200) & (r - b > 120) & (g > 60)
    lab, n = ndimage.label(hot, structure=np.ones((3, 3)))
    sizes = ndimage.sum(hot, lab, range(1, n + 1))
    big = [(int(s), i + 1) for i, s in enumerate(sizes) if s > 30]
    big.sort(reverse=True)
    print(f'== {view}: hot px {int(hot.sum())}, components>30px {len(big)}')
    for s, idx in big[:6]:
        ys, xs = np.where(lab == idx)
        cols = m[ys, xs, :3]
        lum = cols.mean(axis=1)
        top = cols[lum >= np.percentile(lum, 90)]
        print(f'  comp {s}px x{xs.min()}-{xs.max()} y{ys.min()}-{ys.max()}: median {np.median(cols, axis=0).astype(int)} '
              f'brightest10% {np.median(top, axis=0).astype(int)}')
    # Very pale (near white) pixels inside the fire: "pale yellow-white" eye test.
    pale = hot & (b > 150) & (g > 220)
    print(f'  pale white-yellow px in fire (g>220 and b>150): {int(pale.sum())}')
    # Haze: orange-tinted skin ring 3-12 px around the fire.
    ring = ndimage.binary_dilation(hot, iterations=12) & ~ndimage.binary_dilation(hot, iterations=3)
    ring &= m[..., 3] == 255
    cols = m[ring][:, :3]
    print(f'  ring 3-12 px around fire: median {np.median(cols, axis=0).astype(int)}, '
          f'share with g>90 and r>180 {float(((cols[:, 1] > 90) & (cols[:, 0] > 180)).mean()):.3f}')
