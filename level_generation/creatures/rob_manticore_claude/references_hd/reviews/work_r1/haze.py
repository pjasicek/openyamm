import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures'
HD = f'{ROOT}/rob_manticore_claude/references_hd'
BASE = f'{ROOT}/mm7_m278_claude/references_hd'
OUT = f'{HD}/reviews/work_r1'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
items = []
for t, d in {'A': HD, 'B': f'{HD}/tier_b', 'C': f'{HD}/tier_c', 'base': BASE}.items():
    for v in VIEWS:
        items.append((t, v, f'{d}/{v}.png'))
for v in VIEWS[:3]:
    items.append(('prop', v, f'{HD}/prop_wings/{v}.png'))

for t, v, p in items:
    a = np.array(Image.open(p).convert('RGBA'))[:, :, 3].astype(int)
    body = a > 128
    lab, n = ndimage.label(body)
    sizes = np.bincount(lab.ravel())
    sizes[0] = 0
    main = lab == sizes.argmax()
    near = ndimage.binary_dilation(main, iterations=12)
    bg = ~near
    hz = a[bg]
    print(f'{t:4} {v:17} haze px a>0: {int((hz > 0).sum()):7d}  a>8: {int((hz > 8).sum()):6d}  a>32: {int((hz > 32).sum()):5d}  a>64: {int((hz > 64).sum()):5d}  max {hz.max()}')
    if t in ('A', 'B', 'C') and v in ('04_right', '00_three_quarter', '03_left'):
        vis = np.zeros(a.shape + (3,), np.uint8)
        vis[..., 0] = np.clip(a * 8, 0, 255) * bg
        vis[..., 1] = main * 90
        Image.fromarray(vis).save(f'{OUT}/haze_{t}_{v}.png')
