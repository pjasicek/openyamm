"""Debug of wing_squares.py's thresholds at given texels: colour, roughness G, local membrane levels and the component
the texel falls in. Usage: debug_square.py <basecolor png> <metal_rough png> <px> <py> [...]"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

img = np.asarray(Image.open(sys.argv[1]).convert('RGB'), np.float64)
h, w = img.shape[:2]
mr = np.asarray(Image.open(sys.argv[2]).convert('RGB').resize((w, h), Image.BILINEAR), np.float64)
luma = img @ [0.299, 0.587, 0.114]
G = mr[..., 1]


def mean_on(a, sel, s):
    num = ndi.gaussian_filter(np.where(sel, a, 0.0), s)
    den = ndi.gaussian_filter(sel.astype(np.float64), s)
    return num / np.maximum(den, 1e-6)


bright = luma > 0.8 * ndi.maximum_filter(ndi.gaussian_filter(luma, 8), 61)
membrane = bright & (np.abs(G - np.median(G[bright])) < 12)
print('median G of bright', np.median(G[bright]), 'membrane share', membrane.mean())
lg = mean_on(G, membrane, 30)
ll = mean_on(luma, membrane, 30)
cand = (G > lg + 10) & (luma < 0.75 * ll)
op = ndi.binary_opening(cand, iterations=2)
lab, n = ndi.label(op)
a = [int(x) for x in sys.argv[3:]]
for px, py in zip(a[::2], a[1::2]):
    k = lab[py, px]
    s = int((lab == k).sum()) if k else 0
    sl = ndi.find_objects((lab == k).astype(int))[0] if k else None
    print((px, py), 'luma', round(luma[py, px]), 'll', round(ll[py, px]), 'G', round(G[py, px]), 'lg', round(lg[py, px]),
          'cand', bool(cand[py, px]), 'opened', bool(op[py, px]), 'component size', s, 'box', sl)
