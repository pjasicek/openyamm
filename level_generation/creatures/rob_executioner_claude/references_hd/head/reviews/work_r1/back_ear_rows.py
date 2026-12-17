"""Back view: per row, the inner edge of the red ear paint in the render and in the master (reviewer 1)."""
from pathlib import Path

import numpy as np
from PIL import Image

HEAD = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_executioner_claude/references_hd/head')


def red(path: Path) -> np.ndarray:
    m = np.asarray(Image.open(path).convert('RGBA')).astype(int)
    r, g, b, a = m[..., 0], m[..., 1], m[..., 2], m[..., 3]
    return (a == 255) & (r > g + 40) & (r > b + 30) & (r > 90)


mr = red(HEAD / 'input_renders/02_back.png')
mm = red(HEAD / '02_back.png')
print('row | left ear: render inner x, master inner x | right ear: render inner x, master inner x')
for y in range(590, 711, 10):
    vals = []
    for mask in (mr, mm):
        xs = np.where(mask[y, 300:450])[0]
        vals.append(300 + xs.max() if xs.size else -1)
    for mask in (mr, mm):
        xs = np.where(mask[y, 580:730])[0]
        vals.append(580 + xs.min() if xs.size else -1)
    print(f'{y} | {vals[0]:4d} {vals[1]:4d} (in {vals[1] - vals[0]:+d}) | {vals[2]:4d} {vals[3]:4d} (in {vals[2] - vals[3]:+d})')
