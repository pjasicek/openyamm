"""Where does the master paint a different material than the render shows (reviewer 1)?

Classes: hair (dark), skin (red), horn (light ivory/tan), fire (hot). Prints counts of each render->master swap and
saves a map: red = render hair painted as skin, blue = render skin painted dark (beard), green = render hair painted
as horn, magenta = render horn painted as hair/skin, orange = fire.
"""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HEAD = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_executioner_claude/references_hd/head')
OUT = HEAD / 'reviews/work_r1'
VIEWS = ('01_front', '00_three_quarter', '03_left', '02_back', '04_right')


def classes(rgba: np.ndarray) -> dict:
    rgb = rgba[..., :3].astype(int)
    a = rgba[..., 3] >= 250
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    lum = (r + g + b) / 3
    hot = a & (r > 200) & (r - b > 120) & (g > 60)
    horn = a & (lum > 70) & (r - g < 40) & ~hot
    red = a & (r > g + 40) & (r > b + 30) & ~hot
    hair = a & (lum < 50) & ~red
    out = {}
    for k, m in (('hot', hot), ('horn', horn), ('red', red), ('hair', hair)):
        out[k] = ndimage.binary_opening(m, iterations=1)
    return out


for view in VIEWS:
    mi = np.asarray(Image.open(HEAD / f'{view}.png').convert('RGBA'))
    ri = np.asarray(Image.open(HEAD / 'input_renders' / f'{view}.png').convert('RGBA'))
    cm, cr = classes(mi), classes(ri)
    pairs = {
        'hair->skin': cr['hair'] & cm['red'],
        'skin->hair': cr['red'] & cm['hair'],
        'hair->horn': cr['hair'] & cm['horn'],
        'horn->hair': cr['horn'] & cm['hair'],
        'skin->horn': cr['red'] & cm['horn'],
        'horn->skin': cr['horn'] & cm['red'],
        'fire': cm['hot'],
    }
    line = []
    for k, m in pairs.items():
        m = ndimage.binary_opening(m, iterations=2)
        if m.any():
            ys, xs = np.where(m)
            line.append(f'{k} {int(m.sum())} (x{xs.min()}-{xs.max()} y{ys.min()}-{ys.max()})')
        else:
            line.append(f'{k} 0')
        pairs[k] = m
    print(view + ': ' + '; '.join(line))
    canvas = np.zeros((1024, 1024, 3), np.uint8) + 255
    canvas[mi[..., 3] >= 128] = (200, 200, 200)
    canvas[pairs['hair->skin']] = (230, 0, 0)
    canvas[pairs['skin->hair']] = (0, 0, 230)
    canvas[pairs['hair->horn']] = (0, 170, 0)
    canvas[pairs['horn->hair'] | pairs['horn->skin']] = (220, 0, 220)
    canvas[pairs['skin->horn']] = (0, 120, 60)
    canvas[pairs['fire']] = (255, 140, 0)
    Image.fromarray(canvas).save(OUT / f'swap_{view}.png')
