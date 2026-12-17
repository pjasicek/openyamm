import sys
import numpy as np
from PIL import Image
# usage: mouth_x.py img... ; horizontal extent of the dark mouth (opening or lip crease) at rows 760-785,
# and nostril centroids (darkest pixels in y 620-700).
for p in sys.argv[1:]:
    a = np.array(Image.open(p).convert('RGB')).astype(np.float32).mean(axis=2)
    print(p.split('creatures/')[-1])
    for y in (760, 765, 770, 775, 780, 785):
        row = a[y - 2:y + 3, 450:860].mean(axis=0)
        med = np.median(a[700:860, 450:860])
        d = np.nonzero(row < 0.45 * med)[0]
        if len(d):
            print(f'  row {y}: dark x {d[0] + 450}-{d[-1] + 450} centre {(d[0] + d[-1]) / 2 + 450:.0f} n {len(d)}')
    n = a[610:710, 520:780]
    thr = np.percentile(n, 2)
    ys, xs = np.nonzero(n <= thr)
    left = xs < 130
    print(f'  nostril R centroid x {xs[left].mean() + 520:.0f} y {ys[left].mean() + 610:.0f}; '
          f'nostril L centroid x {xs[~left].mean() + 520:.0f} y {ys[~left].mean() + 610:.0f}')
