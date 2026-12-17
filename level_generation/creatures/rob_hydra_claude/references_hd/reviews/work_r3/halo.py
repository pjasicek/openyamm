import os
import numpy as np
from PIL import Image, ImageFilter

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures'
DIRS = ['mm7_m258_claude/references_hd', 'rob_griffin_claude/references_hd', 'rob_griffin_claude/references_hd/tier_c',
        'mm8_m552_claude/references_hd', 'rob_roc_claude/references_hd', 'rob_roc_claude/references_hd/tier_c',
        'mm7_m266_claude/references_hd', 'rob_hydra_claude/references_hd']
for d in DIRS:
    row = []
    for v in ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']:
        im = Image.open(os.path.join(ROOT, d, v + '.png')).convert('RGBA')
        a = np.array(im)[:, :, 3]
        mask = Image.fromarray(((a > 127) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(13))
        far = np.array(mask) == 0
        # visible contribution over black: alpha * max channel / 255
        rgb = np.array(im)[:, :, :3].astype(float)
        vis = a.astype(float) / 255 * rgb.max(axis=2)
        row.append(f'{v[:2]} maxVis {vis[far].max():.1f} px>2 {(vis[far] > 2).sum()}')
    print(d, ' | '.join(row))
