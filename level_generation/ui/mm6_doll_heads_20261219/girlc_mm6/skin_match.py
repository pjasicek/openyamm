"""Give a doll's body skin the hue of its portrait's face skin, in every layer; the portrait face itself stays.

usage: python girlc_mm6/skin_match.py <layer dir> <portrait.png> <prefix> --face cx,cy,rx,ry --body-box x0,y0,x1,y1
       [--light 0.5]
For each layer (<prefix>bod, rhd, rhu, rhb, lho, lhu, lhd) the median of its skin is scaled per channel so that its
proportions are the portrait face's while its brightness stays (each layer keeps its light); --light moves the body
layer's brightness that part of the way to the face's as well. Skin counts softly (blurred test), so edges, cuffs and
clothes keep their colours. In the body the ellipse --face (layer pixels, the portrait face) is left out, its rim
eased over 4 px; its skin median is taken in --body-box only (neck and chest: the
hidden parts under the arms are darker and would skew it). In place.
"""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

parser = argparse.ArgumentParser()
parser.add_argument('layers')
parser.add_argument('portrait')
parser.add_argument('prefix')
parser.add_argument('--face', required=True)
parser.add_argument('--light', type=float, default=0.5)
parser.add_argument('--body-box', required=True)
args = parser.parse_args()


def skin(q):
    r, g, b = q[..., 0], q[..., 1], q[..., 2]
    return (r - b > 25) & (r > 110) & (g > 0.5 * r) & (q[..., 3] > 250)


lum = lambda c: c[..., 0] * 0.3 + c[..., 1] * 0.59 + c[..., 2] * 0.11
p = np.asarray(Image.open(args.portrait).convert('RGBA')).astype(float)
target = np.median(p[skin(p)][:, :3], 0)
fx, fy, rx, ry = (float(v) for v in args.face.split(','))
for key in ('bod', 'rhd', 'rhu', 'rhb', 'lho', 'lhu', 'lhd'):
    path = Path(args.layers) / f'{args.prefix}{key}.png'
    a = np.asarray(Image.open(path).convert('RGBA')).astype(float)
    m = skin(a)
    weight = ndimage.gaussian_filter(m.astype(float), 1.0) * (a[..., 3] > 0)
    if key == 'bod':
        yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
        d = np.sqrt(((xx - fx) / rx) ** 2 + ((yy - fy) / ry) ** 2)
        weight *= np.clip((d - 1) * max(rx, ry) / 4, 0, 1)
        x0, y0, x1, y1 = (int(v) for v in args.body_box.split(','))
        box = np.zeros_like(m)
        box[y0:y1, x0:x1] = True
        m &= (d > 1) & box
    src = np.median(a[m][:, :3], 0)
    gain = (target / lum(target)) / (src / lum(src))
    if key == 'bod':
        gain *= (lum(target) / lum(src)) ** args.light
    a[..., :3] = a[..., :3] * (1 + (gain - 1) * weight[..., None])
    print(key, 'skin', src.round(), 'gain', gain.round(3))
    Image.fromarray(a.round().clip(0, 255).astype(np.uint8)).save(path)
