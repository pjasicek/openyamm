"""Reviewer 1: tier C lame edge heights per view (dark grooves along a vertical strip), to check they meet at seams."""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.signal import find_peaks

C = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_soldier_claude/references_hd/head/tier_c/clean')
STRIPS = {'01_front.png': [(380, 400), (850, 870)], '02_back.png': [(400, 420), (840, 860)],
          '03_left.png': [(700, 720), (900, 920)], '04_right.png': [(400, 420), (600, 620)]}

for name, strips in STRIPS.items():
    img = np.asarray(Image.open(C / name).convert('L')).astype(float)
    for x0, x1 in strips:
        prof = img[560:1080, x0:x1].mean(axis=1)
        prof = np.convolve(prof, np.ones(5) / 5, mode='same')
        peaks, _ = find_peaks(-prof, distance=20, prominence=8)
        print(name, (x0, x1), 'grooves y:', list(peaks + 560))
