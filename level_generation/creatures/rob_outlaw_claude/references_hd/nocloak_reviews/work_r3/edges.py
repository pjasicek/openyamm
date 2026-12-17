"""Reviewer 3: internal edge registration, base render edges (magenta) vs master edges (green), per view and tier."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_outlaw_claude/references_hd')
OUT = ROOT / 'nocloak_reviews' / 'work_r3'


def edges(p, thr):
    im = Image.open(p).convert('RGBA')
    bg = Image.new('RGBA', im.size, (0, 0, 0, 255))
    bg.alpha_composite(im)
    g = np.asarray(bg.convert('L').filter(ImageFilter.GaussianBlur(1.2))).astype(float)
    gx = np.zeros_like(g)
    gy = np.zeros_like(g)
    gx[:, 1:-1] = g[:, 2:] - g[:, :-2]
    gy[1:-1] = g[2:] - g[:-2]
    mag = np.hypot(gx, gy)
    return mag > thr


for t in ['nocloak_a', 'nocloak_b']:
    for v in ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']:
        eb = edges(ROOT / 'nocloak_base' / f'{v}.png', 18)
        em = edges(ROOT / t / f'{v}.png', 30)
        vis = np.zeros(eb.shape + (3,), np.uint8) + 30
        vis[eb] = (220, 0, 220)
        vis[em] = (0, 200, 0)
        vis[eb & em] = (255, 255, 255)
        Image.fromarray(vis).crop((250, 500, 790, 900)).save(OUT / f'edges_{t}_{v}_mid.png')
        Image.fromarray(vis).crop((250, 1150, 790, 1450)).save(OUT / f'edges_{t}_{v}_feet.png')
