"""Give one fitted layer back its original outline (lightly smoothed) where the new art drew it narrower.

usage: python restore_outline.py <fitted layer.png> <current layer.png> <out.png> [--rows y0,y1] [--cols x0,x1] [--sigma 1.5]
       [--level 140] [--nearest]

<fitted layer.png> is conform.py fit's output (the original alpha, colours with bare pixels filled); <current> is the
layer after the later steps. Within --rows and --cols (default all) the alpha becomes the fitted alpha cut to a smooth curve
(sigma, level: conform.smooth_alpha, so only inward), and pixels that were transparent in <current> take the
fitted colours. Used where the repaint left a layer smaller than the bench mask: the sword fingers (rhb) must cover
the grip, the forearm (lho) must not dent where Qwen drew it narrower.
"""
import argparse

import numpy as np
from PIL import Image

import conform

parser = argparse.ArgumentParser()
parser.add_argument('fitted')
parser.add_argument('current')
parser.add_argument('out')
parser.add_argument('--rows')
parser.add_argument('--cols')
parser.add_argument('--sigma', type=float, default=1.5)
parser.add_argument('--level', type=int, default=140)
parser.add_argument('--nearest', action='store_true',
                    help='new pixels copy the nearest opaque pixel of <current> instead of the fitted colours')
args = parser.parse_args()

fitted = np.asarray(Image.open(args.fitted).convert('RGBA')).copy()
current = np.asarray(Image.open(args.current).convert('RGBA')).copy()
h = fitted.shape[0]
y0, y1 = (int(v) for v in args.rows.split(',')) if args.rows else (0, h)
target = np.minimum(fitted[..., 3], conform.smooth_alpha(fitted[..., 3].copy(), sigma=args.sigma, level=args.level))
target[target >= 240] = 255
rows = np.zeros(h, bool)
rows[y0:y1] = True
cols = np.zeros(fitted.shape[1], bool)
x0, x1 = (int(v) for v in args.cols.split(',')) if args.cols else (0, fitted.shape[1])
cols[x0:x1] = True
use = rows[:, None] & cols[None, :] & (target > current[..., 3])
fresh = use & (current[..., 3] == 0)
if args.nearest:
    from scipy import ndimage
    _, (iy, ix) = ndimage.distance_transform_edt(current[..., 3] < 200, return_indices=True)
    current[..., :3][fresh] = current[iy[fresh], ix[fresh], :3]
    # Copied colours form streaks; blur them with their neighbours (the fresh pixels and a 2 px ring only).
    zone = ndimage.binary_dilation(fresh, iterations=2) & (current[..., 3] > 0)
    zone[use] = True
    weight = ndimage.gaussian_filter(zone.astype(float), 1.5)
    for c in range(3):
        blurred = ndimage.gaussian_filter(np.where(zone, current[..., c], 0).astype(float), 1.5)
        channel = current[..., c]
        channel[fresh] = np.clip(blurred[fresh] / np.maximum(weight[fresh], 1e-6), 0, 255).astype(np.uint8)
else:
    current[..., :3][fresh] = fitted[..., :3][fresh]
current[..., 3][use] = target[use]
print('alpha raised px', int(use.sum()))
Image.fromarray(current, 'RGBA').save(args.out)
