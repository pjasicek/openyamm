"""Alpha histogram buckets and haze outside the body for each given PNG.

The body is the largest component of alpha >= 200, closed and hole-filled; haze is alpha > 0 farther than
6 px from it.
"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage

for path in sys.argv[1:]:
    a = np.asarray(Image.open(path).convert('RGBA'))
    al = a[..., 3]
    edges = [0, 1, 8, 32, 64, 128, 200, 255, 256]
    hist = np.histogram(al, bins=edges)[0]
    body = al >= 200
    lab, cnt = ndimage.label(body)
    if cnt:
        sizes = ndimage.sum(body, lab, range(1, cnt + 1))
        body = lab == (int(np.argmax(sizes)) + 1)
    body = ndimage.binary_fill_holes(ndimage.binary_closing(body, iterations=3))
    near = ndimage.binary_dilation(body, iterations=6)
    haze = (al > 0) & ~near
    hazeStrong = (al > 64) & ~near
    rgbHaze = a[..., :3][haze]
    meanRgb = rgbHaze.mean(axis=0).round(1).tolist() if haze.any() else None
    meanA = float(al[haze].mean()) if haze.any() else 0
    print(path.split('/creatures/')[-1], 'buckets[0|1-7|8-31|32-63|64-127|128-199|200-254|255]=',
          hist.tolist(), 'haze px', int(haze.sum()), 'haze>64', int(hazeStrong.sum()),
          'haze mean a', round(meanA, 1), 'rgb', meanRgb)
