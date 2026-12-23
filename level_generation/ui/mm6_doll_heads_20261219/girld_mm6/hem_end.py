"""Carry the skirt's hem on to the skirt's right edge along its line (girld: a thick gold block with a dark notch
before it sat there, left from the hand that Qwen painted on the hip).

usage: python girld_mm6/hem_end.py <bod.png> <out.png> --cols x0,x1 --fit f0,f1 [--above 8] [--below 6]
       [--feather 3] [--col-feather 1] [--search 300,345]

The hem's lower edge (its lowest gold row) is measured in columns f0..f1 and continued as a straight line into
columns x0..x1. There each column gets the hem's median profile across it (the rows from --above over the lower
edge to --below under it, each measured column aligned on its own lower edge), placed on the line; its top rows are
eased into the skirt above over --feather rows. The alpha stays. A guide for a Qwen pass (pose_repaint.py ...
--only bod).
"""
import argparse

import numpy as np
from PIL import Image

parser = argparse.ArgumentParser()
parser.add_argument('src')
parser.add_argument('out')
parser.add_argument('--cols', required=True)
parser.add_argument('--fit', required=True)
parser.add_argument('--above', type=int, default=8)
parser.add_argument('--below', type=int, default=6)
parser.add_argument('--feather', type=int, default=3)
parser.add_argument('--col-feather', type=int, default=1, help='columns over which x0.. eases in from the left')
parser.add_argument('--search', default='300,345', help='rows to look for the hem in')
args = parser.parse_args()
image = np.asarray(Image.open(args.src).convert('RGBA')).astype(float)
out = image.copy()
x0, x1 = (int(v) for v in args.cols.split(','))
f0, f1 = (int(v) for v in args.fit.split(','))
r, g, b = image[..., 0], image[..., 1], image[..., 2]
gold = (r > 150) & (g > 110) & (b < 110) & (image[..., 3] > 128)


SEARCH = tuple(int(v) for v in args.search.split(','))


def hem(x):
    rows = np.nonzero(gold[SEARCH[0]:SEARCH[1], x])[0]
    return SEARCH[0] + rows[-1] if len(rows) else None


measured = [(x, hem(x)) for x in range(f0, f1 + 1) if hem(x) is not None]
xs, hs = np.array(measured, float).T
slope, offset = np.polyfit(xs, hs, 1)
print('hem line: row = %.2f + %.3f x' % (offset, slope))
ks = np.arange(-args.above, args.below + 1)
profile = np.median([[image[int(h) + k, int(x), :3] for k in ks] for x, h in measured], axis=0)
for x in range(x0, x1 + 1):
    target = offset + slope * x
    for y in range(int(np.floor(target)) - args.above, int(np.ceil(target)) + args.below + 1):
        k = y - target
        i = np.clip(k + args.above, 0, len(ks) - 1)
        i0 = int(np.floor(i))
        i1 = min(i0 + 1, len(ks) - 1)
        colour = profile[i0] * (1 - (i - i0)) + profile[i1] * (i - i0)
        w = np.clip((k + args.above) / args.feather, 0, 1) * min(1.0, (x - x0 + 1) / args.col_feather)
        out[y, x, :3] = out[y, x, :3] * (1 - w) + colour * w
Image.fromarray(out.round().clip(0, 255).astype(np.uint8), 'RGBA').save(args.out)
