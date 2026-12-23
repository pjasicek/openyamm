"""Match a forearm layer's skin to the body's upper arm at the elbow (one gain per channel for the whole layer).

usage: python girlc_mm6/arm_match.py <row> <layer dir> --keys lho,lhu,lhd [--band 10] [--limit 0.85,1.15]
For each key the layer's top outline row on the canvas is found (poses.geometry, points doubled); the skin median of
the forearm's top --band rows is compared with the body's skin median in the --band rows just above, over the same
columns, and the forearm's skin is scaled per channel by their ratio (clipped to --limit), softly by skin weight, so
the tone does not step at the elbow. --hue: instead the forearm's hue over its whole skin (channel proportions)
becomes the upper arm's (the body's skin in the --upper rows above the joint), its brightness at the joint matched as
above; for forearm layers that came out more peach than the upper arm all the way down (girlc). In place. Run
elbow_seam.py afterwards for the last pixels at the joint.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, ".")
import poses  # noqa: E402

parser = argparse.ArgumentParser()
parser.add_argument('row', type=int)
parser.add_argument('layers')
parser.add_argument('--keys', default='lho,lhu,lhd')
parser.add_argument('--band', type=int, default=10)
parser.add_argument('--limit', default='0.85,1.15')
parser.add_argument('--hue', action='store_true')
parser.add_argument('--upper', type=int, default=40)
args = parser.parse_args()
lo, hi = (float(v) for v in args.limit.split(','))
names = poses.assets(args.row)
geo = poses.geometry(args.row)


def skin(q):
    r, g, b = q[..., 0], q[..., 1], q[..., 2]
    return (r - b > 25) & (r > 110) & (g > 0.5 * r) & (q[..., 3] > 250)


body = np.asarray(Image.open(Path(args.layers) / f"{names['bod']}.png").convert('RGBA')).astype(float)
bx, by = geo['bod'][0] * 2, geo['bod'][1] * 2
for key in args.keys.split(','):
    path = Path(args.layers) / f'{names[key]}.png'
    arm = np.asarray(Image.open(path).convert('RGBA')).astype(float)
    ax, ay = geo[key][0] * 2, geo[key][1] * 2
    ms = skin(arm)
    rows = np.flatnonzero(ms.any(1))
    top = rows[0]
    band = ms[top:top + args.band]
    cols = np.flatnonzero(band.any(0))
    fore = arm[top:top + args.band][band][:, :3]
    y0 = ay + top - by  # the arm's top row in body coordinates
    sub = body[max(y0 - args.band, 0):y0, ax - bx + cols.min():ax - bx + cols.max() + 1]
    upper = sub[skin(sub)][:, :3]
    if len(upper) < 10 or len(fore) < 10:
        print(key, 'too little skin at the joint, unchanged')
        continue
    gain = np.median(upper, 0) / np.median(fore, 0)
    if args.hue:
        lum = lambda c: c[..., 0] * 0.3 + c[..., 1] * 0.59 + c[..., 2] * 0.11
        sub2 = body[max(y0 - args.upper, 0):y0, ax - bx + cols.min():ax - bx + cols.max() + 1]
        up = np.median(sub2[skin(sub2)][:, :3], 0)
        whole = np.median(arm[ms][:, :3], 0)
        gain = (up / lum(up)) / (whole / lum(whole)) * (lum(np.median(upper, 0)) / lum(np.median(fore, 0)))
    gain = np.clip(gain, lo, hi)
    weight = ndimage.gaussian_filter(ms.astype(float), 1.0) * (arm[..., 3] > 0)
    arm[..., :3] = arm[..., :3] * (1 + (gain - 1) * weight[..., None])
    print(key, 'upper', np.median(upper, 0).round(), 'forearm', np.median(fore, 0).round(), 'gain', gain.round(3))
    Image.fromarray(arm.round().clip(0, 255).astype(np.uint8)).save(path)
