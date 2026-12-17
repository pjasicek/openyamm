import os
import numpy as np
from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures'
ITEMS = [
    ('rise_of_baa/native/xm1195/standing_views.png', 'Maestro xm1195 (all views)'),
    ('rob_roc_claude/references_hd/tier_c/00_three_quarter.png', 'roc C 00'),
    ('rise_of_baa/native/xm1193/standing_views.png', 'Maestro xm1193'),
    ('rob_roc_claude/references_hd/00_three_quarter.png', 'roc A 00'),
    ('rise_of_baa/native/xm1082/standing_views.png', 'Maestro xm1082'),
    ('rob_griffin_claude/references_hd/00_three_quarter.png', 'griffin A 00'),
]
for p, label in ITEMS:
    im = np.array(Image.open(os.path.join(ROOT, p)).convert('RGBA')).astype(float)
    m = im[:, :, 3] > 200
    rgb = im[:, :, :3][m]
    lum = rgb @ np.array([0.299, 0.587, 0.114])
    dark = rgb[lum < np.percentile(lum, 80)]
    print(f'{label}: mean RGB {rgb.mean(axis=0).round(0)} mean luma {lum.mean():.0f} median luma {np.median(lum):.0f} '
          f'mean RGB of darkest 80% {dark.mean(axis=0).round(0)}')
