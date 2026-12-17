import sys
import numpy as np
from PIL import Image

for p in sys.argv[1:]:
    a = np.array(Image.open(p).convert('RGBA'))[..., 3]
    vals = [0, 1, 16, 64, 128, 200, 250, 254, 255]
    counts = [(int((a >= v).sum())) for v in vals]
    # stray: alpha>0 pixels farther than 12 px from the main body (alpha>128)
    from scipy import ndimage
    body = a > 128
    dist = ndimage.distance_transform_edt(~body)
    stray = (a > 8) & (dist > 12)
    haze = (a > 0) & (a <= 8) & (dist > 12)
    print(p.split('/')[-2] + '/' + p.split('/')[-1], 'max', int(a.max()), 'ge', dict(zip(vals, counts)),
          'stray(a>8,>12px)', int(stray.sum()), 'max_stray_a', int(a[stray].max()) if stray.any() else 0,
          'haze(a1-8)', int(haze.sum()))
