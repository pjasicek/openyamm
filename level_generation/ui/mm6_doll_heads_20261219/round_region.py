"""Round a doll's outline inward inside one canvas region (a mask corner on the breast, a notch at the elbow seam).

usage: python round_region.py <character row> <layer dir> <out dir> --region x0,y0,x1,y1 [--sigma 6] [--level 180]
       [--ease 6] [--body-point X,Y]

For every pose (body plus the arm layers it shows) the drawn outline is blurred (sigma in x2 canvas pixels) and cut
at --level; inside --region (eased over --ease px at its border) each layer's alpha is lowered to it. Only
inward: nothing is added, so the bench masks stay covered. The cut is the same for every pose a layer is in.
"""
import argparse
import shutil
from pathlib import Path

import numpy as np
from PIL import Image

import conform
import poses

parser = argparse.ArgumentParser()
parser.add_argument('row', type=int)
parser.add_argument('layers')
parser.add_argument('out')
parser.add_argument('--region', required=True)
parser.add_argument('--sigma', type=float, default=6)
parser.add_argument('--level', type=int, default=180)
parser.add_argument('--ease', type=int, default=6)
parser.add_argument('--body-point')
args = parser.parse_args()

out = Path(args.out)
out.mkdir(parents=True, exist_ok=True)
for path in Path(args.layers).glob('*.png'):
    if path.resolve() != (out / path.name).resolve():
        shutil.copyfile(path, out / path.name)
names = poses.assets(args.row)
poses.BODY_POINT = (tuple(int(v) for v in args.body_point.split(',')) if args.body_point
                    else conform.original_points(args.row))
points = poses.geometry(args.row)
images = {asset: np.asarray(Image.open(Path(args.layers) / f'{asset}.png').convert('RGBA')).copy()
          for asset in set(names.values())}
x0, y0, x1, y1 = (int(v) for v in args.region.split(','))
ys, xs = np.mgrid[0:756, 0:350]
inside = np.minimum.reduce([xs - x0, x1 - xs, ys - y0, y1 - ys]).astype(float)
weight = np.clip(inside / max(args.ease, 1), 0, 1)
limit = {asset: image[..., 3].astype(float) for asset, image in images.items()}
for keys in poses.POSES.values():
    keys = ('bod',) + keys
    canvas = Image.new('RGBA', (350, 756))
    for key in keys:
        canvas.alpha_composite(Image.fromarray(images[names[key]], 'RGBA'), (points[key][0] * 2, points[key][1] * 2))
    alpha = np.asarray(canvas)[..., 3].copy()
    rounded = conform.smooth_alpha(alpha, sigma=args.sigma, level=args.level).astype(float)
    cut = alpha * (1 - weight) + np.minimum(alpha, rounded) * weight
    scale = np.where(alpha > 0, cut / np.maximum(alpha, 1), 1)
    for key in keys:
        asset = names[key]
        x, y = points[key][0] * 2, points[key][1] * 2
        h, w = limit[asset].shape
        limit[asset] = np.minimum(limit[asset], images[asset][..., 3] * scale[y:y + h, x:x + w])
for asset, image in images.items():
    new = limit[asset].round().astype(np.uint8)
    print(asset, 'alpha lowered px', int((new < image[..., 3]).sum()))
    image[..., 3] = new
    image[new == 0] = 0
    Image.fromarray(image, 'RGBA').save(out / f'{asset}.png')
