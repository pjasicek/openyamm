"""Count stray alpha (alpha > thr) pixels farther than gap px from the main body, and save a speck map.

usage: python3 specks.py <out_png_prefix> <png>...
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

prefix = Path(sys.argv[1])
for p in sys.argv[2:]:
    a = np.asarray(Image.open(p).convert('RGBA'))[..., 3]
    body = a > 127
    lab, n = ndimage.label(body)
    if n == 0:
        continue
    sizes = ndimage.sum(body, lab, range(1, n + 1))
    main = lab == (int(np.argmax(sizes)) + 1)
    near = ndimage.binary_dilation(main, iterations=6)
    stray = (a > 4) & ~near
    lab2, n2 = ndimage.label(stray)
    big = 0
    if n2:
        s2 = ndimage.sum(stray, lab2, range(1, n2 + 1))
        big = int((s2 >= 20).sum())
    islands = n - 1
    print(Path(p).parent.name, Path(p).name, 'stray_px', int(stray.sum()), 'stray_blobs>=20px', big,
          'max_stray_alpha', int(a[stray].max()) if stray.any() else 0, 'opaque_islands', islands)
    vis = np.zeros(a.shape + (3,), np.uint8)
    vis[main] = (90, 90, 90)
    vis[stray] = (255, 0, 255)
    Image.fromarray(vis).resize((a.shape[1] // 2, a.shape[0] // 2), Image.NEAREST).save(
        f'{prefix}_{Path(p).parent.name}_{Path(p).stem}.png')
