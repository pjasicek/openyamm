from pathlib import Path
import numpy as np
from PIL import Image
from scipy.signal import find_peaks

C = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_soldier_claude/references_hd/head/tier_c/clean')
# columns near the cheek / side area of each view
cols = {'01_front': [(340, 380), (880, 915)], '02_back': [(335, 375), (890, 925)],
        '03_left': [(600, 700), (880, 940)], '04_right': [(400, 500), (360, 400)]}
for view, spans in cols.items():
    g = np.asarray(Image.open(C / f'{view}.png').convert('L')).astype(np.float32)
    for x0, x1 in spans:
        prof = g[:, x0:x1].mean(axis=1)
        # lame lower edges show as dark gaps: find minima
        pk, _ = find_peaks(-prof[600:1110], distance=25, prominence=8)
        print(view, (x0, x1), 'gaps at y:', list(pk + 600))
