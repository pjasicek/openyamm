import sys
import numpy as np
from PIL import Image
from scipy import ndimage

NEW = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fallen_angel_claude/references_hd/'
BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m150_claude/references_hd/'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']


def stats(path):
    im = Image.open(path)
    a = np.array(im.convert('RGBA'))
    al = a[..., 3].astype(int)
    h, w = al.shape
    fg = al >= 128
    ys, xs = np.nonzero(al > 0)
    bbox = (xs.min(), ys.min(), xs.max(), ys.max()) if len(xs) else None
    semi = ((al > 0) & (al < 250)).sum()
    lab, n = ndimage.label(al > 16)
    sizes = ndimage.sum(np.ones_like(al), lab, range(1, n + 1)) if n else []
    big = int(np.argmax(sizes)) + 1 if n else 0
    stray = [(int(s)) for i, s in enumerate(sizes) if i + 1 != big]
    stray_px = int(sum(stray))
    # white halo: edge pixels (fg boundary) brightness
    edge = fg & ~ndimage.binary_erosion(fg, iterations=2)
    rgb = a[..., :3].astype(int)
    edge_lum = rgb[edge].mean() if edge.any() else 0
    return dict(mode=im.mode, size=im.size, bbox=bbox, fg=int(fg.sum()), semi=int(semi),
                comps=n, stray_comps=len(stray), stray_px=stray_px, max_stray=max(stray) if stray else 0,
                edge_lum=round(float(edge_lum), 1)), fg


def iou(a, b):
    return (a & b).sum() / max(1, (a | b).sum())


for v in VIEWS:
    s, fg = stats(NEW + v + '.png')
    sb, fgb = stats(BASE + v + '.png')
    print(v, 'NEW', s)
    print(v, 'BASE', sb)
    print(v, 'IoU', round(float(iou(fg, fgb)), 3))
