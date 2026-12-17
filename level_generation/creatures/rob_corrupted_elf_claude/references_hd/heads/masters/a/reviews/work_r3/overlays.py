from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_elf_claude/references_hd/heads')
HEAD = ROOT / 'masters/a/head'
BASE = ROOT / 'masters/a/base'
OUT = ROOT / 'masters/a/reviews/work_r3'

VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']


def on_grey(im):
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    return bg.convert('RGB')


def edges(rgb):
    g = rgb.convert('L').filter(ImageFilter.GaussianBlur(1.5)).filter(ImageFilter.FIND_EDGES)
    arr = np.array(g).astype(float)
    return arr


for v in VIEWS:
    m = Image.open(HEAD / f'{v}.png').convert('RGBA')
    b = Image.open(BASE / f'{v}.png').convert('RGBA')
    mg = on_grey(m)
    bg = on_grey(b)
    blend = Image.blend(mg, bg, 0.5)
    # base edges in red over master
    e = edges(bg)
    thr = np.percentile(e, 93)
    arr = np.array(mg).copy()
    mask = e > thr
    arr[mask] = (255, 0, 0)
    # base alpha outline in cyan
    ba = np.array(b)[..., 3] > 127
    ma = np.array(m)[..., 3] > 127
    from scipy import ndimage
    bo = ba & ~ndimage.binary_erosion(ba, iterations=2)
    mo = ma & ~ndimage.binary_erosion(ma, iterations=2)
    arr2 = np.array(mg).copy()
    arr2[bo] = (0, 255, 255)
    arr2[mo] = (255, 0, 255)
    Image.fromarray(arr).save(OUT / f'edges_{v}.png')
    blend.save(OUT / f'blend_{v}.png')
    Image.fromarray(arr2).save(OUT / f'outline_{v}.png')
