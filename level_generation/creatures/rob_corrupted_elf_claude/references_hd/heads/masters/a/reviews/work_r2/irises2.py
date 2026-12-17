from pathlib import Path
from PIL import Image
import numpy as np

H = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_elf_claude/references_hd/heads')
paths = {
    'final': H / 'masters/a/head/01_front.png',
    'preconform': H / 'masters/a/head/raw/preconform/01_front.png',
    'raw_run1': H / 'masters/a/head/raw/run1_01_front_1.png',
    'base': H / 'masters/a/base/01_front.png',
}
for name, p in paths.items():
    im = Image.open(p).convert('RGB')
    if im.size != (1254, 1254):
        print(name, 'size', im.size)
        im = im.resize((1254, 1254), Image.LANCZOS)
    a = np.array(im).astype(float)
    lum = a.mean(axis=2)
    out = [name]
    for x0, x1 in ((480, 660), (680, 880)):
        reg = lum[512:565, x0:x1]
        ys, xs = np.nonzero(reg < 70)
        out.append(f'eye x {xs.mean() + x0:.0f} y {ys.mean() + 512:.0f} (n {xs.size})')
    reg = lum[700:820, 600:720]
    out.append(f'mouth row {int(reg.mean(axis=1).argmin()) + 700}')
    print(' | '.join(out))
