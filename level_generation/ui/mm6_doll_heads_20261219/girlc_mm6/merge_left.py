"""Lay a Qwen repaint of a box back into a layer, but only left of a curve: the portrait's face right of it, and any
--keep box (the earring), stay pixel for pixel (girlc's hair and neck beside the jaw, 2026-12-23).

usage: python girlc_mm6/merge_left.py <layer.png> <qwen.png> <out.png> --box x0,y0,x1,y1 --curve "y:x ..."
       [--keep x0,y0,x1,y1 ...] [--feather 2]
<qwen.png> is a repaint of hand_input.py's picture of --box. Layer coordinates. In each row the repaint replaces the
colours left of the curve (a monotone spline; rows above its first point and below its last take its end values),
eased out over --feather px toward the curve and the box border. The alpha stays.
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.interpolate import PchipInterpolator


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('layer')
    parser.add_argument('qwen')
    parser.add_argument('out')
    parser.add_argument('--box', required=True)
    parser.add_argument('--curve', required=True)
    parser.add_argument('--keep', nargs='*', default=[])
    parser.add_argument('--feather', type=float, default=2)
    args = parser.parse_args()
    layer = np.asarray(Image.open(args.layer).convert('RGBA')).astype(float)
    x0, y0, x1, y1 = (int(v) for v in args.box.split(','))
    size = (x1 - x0, y1 - y0)
    repaint = np.asarray(Image.open(args.qwen).convert('RGB').resize(size, Image.Resampling.LANCZOS), float)
    pts = np.array([[float(v) for v in p.split(':')] for p in args.curve.split()])
    curve = PchipInterpolator(pts[:, 0], pts[:, 1])
    inside = np.zeros((size[1], size[0]), bool)
    for j in range(size[1]):
        y = min(max(y0 + j + 0.5, pts[0, 0]), pts[-1, 0])
        inside[j] = np.arange(x0, x1) + 0.5 < float(curve(y))
    for box in args.keep:
        kx0, ky0, kx1, ky1 = (int(v) for v in box.split(','))
        inside[max(ky0 - y0, 0):max(ky1 - y0, 0), max(kx0 - x0, 0):max(kx1 - x0, 0)] = False
    padded = np.pad(inside, 1)
    weight = np.clip(ndimage.distance_transform_edt(padded)[1:-1, 1:-1] / max(args.feather, 1e-3), 0, 1)
    region = layer[y0:y1, x0:x1]
    region[..., :3] = region[..., :3] * (1 - weight[..., None]) + repaint * weight[..., None]
    Image.fromarray(layer.clip(0, 255).astype(np.uint8), 'RGBA').save(args.out)


if __name__ == '__main__':
    main()
