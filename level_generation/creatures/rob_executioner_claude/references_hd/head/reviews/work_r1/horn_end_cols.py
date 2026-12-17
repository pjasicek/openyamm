"""04_right horn end over the brow: lowest horn pixel per column, render versus master (reviewer 1)."""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HEAD = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_executioner_claude/references_hd/head')


def horn(path: Path) -> np.ndarray:
    m = np.asarray(Image.open(path).convert('RGBA')).astype(int)
    r, g, b, a = m[..., 0], m[..., 1], m[..., 2], m[..., 3]
    lum = (r + g + b) / 3
    hot = (r > 200) & (r - b > 120) & (g > 60)
    h = (a == 255) & (lum > 70) & (r - g < 40) & ~hot
    h = ndimage.binary_closing(ndimage.binary_opening(h, iterations=1), iterations=3)
    return h


for view, cols in (('04_right', range(610, 716, 8)), ('01_front', list(range(400, 470, 8)) + list(range(560, 625, 8)))):
    hr = horn(HEAD / 'input_renders' / f'{view}.png')
    hm = horn(HEAD / f'{view}.png')
    print(f'== {view}: column | render lowest horn y | master lowest horn y (in rows 480-640)')
    for x in cols:
        yr = np.where(hr[480:640, x])[0]
        ym = np.where(hm[480:640, x])[0]
        a = 480 + yr.max() if yr.size else -1
        b = 480 + ym.max() if ym.size else -1
        print(f'  {x}: {a} {b} ({b - a:+d})')
