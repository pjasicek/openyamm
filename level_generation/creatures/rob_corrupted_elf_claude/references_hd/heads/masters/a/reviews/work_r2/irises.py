from pathlib import Path
from PIL import Image
import numpy as np

PROJ = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_elf_claude/references_hd/heads')
for name, p in (('master', PROJ / 'masters/a/head/01_front.png'), ('base', PROJ / 'masters/a/base/01_front.png')):
    a = np.array(Image.open(p).convert('RGB')).astype(float)
    lum = a.mean(axis=2)
    for x0, x1 in ((480, 660), (680, 880)):
        reg = lum[500:570, x0:x1]
        dark = reg < 70
        ys, xs = np.nonzero(dark)
        print(name, (x0, x1), 'dark px', dark.sum(), 'centroid x', round(xs.mean() + x0, 1), 'y', round(ys.mean() + 500, 1))
    # mouth line: darkest row in mouth window
    reg = lum[700:820, 600:720]
    rowmean = reg.mean(axis=1)
    print(name, 'mouth darkest row', int(rowmean.argmin()) + 700)
    reg = lum[700:820, 560:780]
    # mouth corners: columns where lip-red differs
    red = a[700:820, 560:780, 0] - a[700:820, 560:780, 2]
