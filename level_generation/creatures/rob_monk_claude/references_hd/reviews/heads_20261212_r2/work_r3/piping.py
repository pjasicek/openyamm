import numpy as np
from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/'


def bright_yellow(p, box):
    a = np.array(Image.open(p).convert('RGBA')).astype(float)
    x0, y0, x1, y1 = box
    c = a[y0:y1, x0:x1]
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    m = (c[..., 3] > 200) & (r > 150) & (g > 120) & (b < 120) & (g > 0.6 * r)
    # top 30 % by brightness among those
    v = c[..., :3][m]
    if len(v) == 0:
        return None
    l = v.sum(axis=1)
    top = v[l >= np.percentile(l, 70)]
    return len(v), top.mean(axis=0).round(), np.median(v, axis=0)


# body piping: around the hood opening of the C body front (crop 400..640 x 0..300)
print('body C piping', bright_yellow(ROOT + 'tier_c/01_front.png', (440, 90, 600, 290)))
print('head C piping L', bright_yellow(ROOT + 'head/tier_c/01_front.png', (440, 560, 485, 840)))
print('head C piping R', bright_yellow(ROOT + 'head/tier_c/01_front.png', (760, 560, 810, 840)))
print('head C piping side', bright_yellow(ROOT + 'head/tier_c/03_left.png', (190, 420, 500, 1100)))
