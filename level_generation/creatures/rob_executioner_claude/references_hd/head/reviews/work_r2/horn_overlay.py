"""Reviewer 2: input horn/hair-cap edges over masters for the back and left views, and the 04 horn patch."""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HEAD = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_executioner_claude/references_hd/head')
OUT = HEAD / 'reviews' / 'work_r2'


def rgba(p):
    return np.asarray(Image.open(p).convert('RGBA')).astype(np.int32)


def smooth(mask):
    st = np.ones((3, 3), bool)
    m = ndimage.binary_closing(mask, st, iterations=3)
    m = ndimage.binary_opening(m, st, iterations=3)
    lab, n = ndimage.label(m)
    sizes = np.bincount(lab.ravel())
    sizes[0] = 0
    return (sizes > 2000)[lab]


for v, box in (('02_back', (90, 230, 940, 560)), ('03_left', (280, 230, 740, 620))):
    m = rgba(HEAD / f'{v}.png')
    r = rgba(HEAD / 'input_renders' / f'{v}.png')
    rr, gg, bb, aa = r[..., 0], r[..., 1], r[..., 2], r[..., 3]
    mx = np.maximum(np.maximum(rr, gg), bb)
    hair = smooth((aa > 127) & (mx < 60))
    e = hair & ~ndimage.binary_erosion(hair, np.ones((3, 3), bool))
    al = m[..., 3:4] / 255.0
    comp = (m[..., :3] * al + 128 * (1 - al)).astype(np.uint8)
    comp[e] = (0, 255, 255)
    x0, y0, x1, y1 = box
    Image.fromarray(comp[y0:y1, x0:x1]).save(OUT / f'haircap_{v}.png')

# 04 horn patch, nearest x4, master beside input
m = Image.open(HEAD / '04_right.png').convert('RGB').crop((600, 470, 730, 620))
r = Image.open(HEAD / 'input_renders' / '04_right.png').convert('RGB').crop((600, 470, 730, 620))
s = Image.new('RGB', (m.width * 8 + 10, m.height * 4))
s.paste(r.resize((m.width * 4, m.height * 4), Image.NEAREST), (0, 0))
s.paste(m.resize((m.width * 4, m.height * 4), Image.NEAREST), (m.width * 4 + 10, 0))
s.save(OUT / 'horn_patch_04.png')
