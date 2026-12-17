import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures'
HD = f'{ROOT}/rob_manticore_claude/references_hd'
BASE = f'{ROOT}/mm7_m278_claude/references_hd'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
items = []
for t, d in {'A': HD, 'B': f'{HD}/tier_b', 'C': f'{HD}/tier_c', 'base': BASE}.items():
    for v in VIEWS:
        items.append((t, v, f'{d}/{v}.png'))
for v in VIEWS[:3]:
    items.append(('prop', v, f'{HD}/prop_wings/{v}.png'))

for t, v, p in items:
    rgba = np.array(Image.open(p).convert('RGBA')).astype(int)
    a = rgba[:, :, 3]
    hi = a > 128
    ys, xs = np.nonzero(hi)
    bbox = (xs.min(), ys.min(), xs.max(), ys.max())
    lab, n = ndimage.label(hi)
    sizes = np.bincount(lab.ravel())[1:]
    big = sorted(sizes, reverse=True)[:4]
    strays = int((sizes < 200).sum())
    low = int(((a > 0) & (a <= 128)).sum())
    mid = int(((a > 16) & (a < 240)).sum())
    # white halo: semi-transparent edge pixels that are bright
    edge = (a > 16) & (a < 240)
    bright = int((edge & (rgba[:, :, :3].min(axis=2) > 200)).sum())
    # RGB under alpha 0
    rgb0 = int(((a == 0) & (rgba[:, :, :3].sum(axis=2) > 0)).sum())
    print(f'{t:4} {v:17} amax={a.max()} bbox>128={bbox} margins L{bbox[0]} T{bbox[1]} R{1535-bbox[2]} B{1023-bbox[3]} '
          f'islands={n} top={big} small<200px={strays} lowA={low} edge={mid} brightEdge={bright} rgbUnderA0={rgb0}')
