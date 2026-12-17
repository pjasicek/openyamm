from pathlib import Path
from PIL import Image
import numpy as np
from scipy import ndimage

H = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_elf_claude/references_hd/heads/masters/a/head')
OUT = H.parent / 'reviews/work_r2'
for v in ('00_three_quarter', '01_front', '02_back', '03_left', '04_right'):
    im = Image.open(H / f'{v}.png').convert('RGBA')
    a = np.array(im).astype(float)
    m = a[:, :, 3] > 0
    edge = m & ~ndimage.binary_erosion(m, iterations=2)
    inner = ndimage.binary_erosion(m, iterations=2) & ~ndimage.binary_erosion(m, iterations=8)
    le = a[:, :, :3][edge].mean(axis=1)
    li = a[:, :, :3][inner].mean(axis=1)
    # only top half (hair edges)
    top = np.zeros_like(m); top[:700] = True
    le_t = a[:, :, :3][edge & top].mean(axis=1)
    li_t = a[:, :, :3][inner & top].mean(axis=1)
    print(v, 'edge lum', round(le.mean(), 1), 'inner lum', round(li.mean(), 1), '| top half edge', round(le_t.mean(), 1),
          'inner', round(li_t.mean(), 1), 'edge px <40 lum', int((le_t < 40).sum()), 'of', le_t.size)
    # light background composite crop for viewing top hair edge
    bg = Image.new('RGBA', im.size, (235, 235, 235, 255))
    bg.alpha_composite(im)
    bg.crop((300, 100, 1000, 450)).resize((1400, 700), Image.NEAREST).convert('RGB').save(OUT / f'edge_{v}.png')
