from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_outlaw_claude/references_hd')
WORK = ROOT / 'nocloak_reviews' / 'work_r1'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']

for tier in ['nocloak_a', 'nocloak_b']:
    panels = []
    for view in VIEWS:
        fm = Image.open(ROOT / tier / 'raw' / f'conform_fill_{view}.png').convert('RGBA')
        arr = np.array(fm)
        nz = arr[..., :3].max(axis=2) > 0
        if arr.shape[2] == 4:
            nz = nz & (arr[..., 3] > 0) | ((arr[..., 3] > 0) & (arr[..., 3] < 255))
        print(tier, view, fm.size, fm.mode, 'unique colours', len(np.unique(arr.reshape(-1, 4), axis=0)))
        img = Image.open(ROOT / tier / f'{view}.png').convert('RGBA')
        bg = Image.new('RGBA', img.size, (128, 128, 128, 255))
        bg.alpha_composite(img)
        dim = np.array(bg.convert('RGB')).astype(float) * 0.45
        col = np.array(fm.convert('RGB')).astype(float)
        mark = col.max(axis=2) > 20
        dim[mark] = col[mark]
        panels.append(Image.fromarray(dim.astype(np.uint8)).crop((250, 0, 780, 1480)))
    w = sum(p.width for p in panels)
    out = Image.new('RGB', (w, 1480))
    x = 0
    for p in panels:
        out.paste(p, (x, 0))
        x += p.width
    out.resize((w // 2, 740)).save(WORK / f'fillmap_{tier[-1]}.png')
