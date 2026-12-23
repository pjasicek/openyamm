"""Make one part of a doll layer smaller (a hand), or larger within --limit, easing back to full size toward
the rest (the forearm).

usage: python shrink_part.py <layer.png> <out.png> --center X,Y --toward X,Y --scale 0.85 [--ramp 8]

--center is the joint (the wrist), --toward a point of the part (the fingertips). Pixels past the joint, toward the
part, are scaled by --scale about the joint; over --ramp px before and after it the scale eases to 1, so the forearm
joins without a step. Alpha only shrinks into the old outline, never past it.
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage

parser = argparse.ArgumentParser()
parser.add_argument('layer')
parser.add_argument('out')
parser.add_argument('--center', required=True)
parser.add_argument('--toward', required=True)
parser.add_argument('--scale', type=float, required=True)
parser.add_argument('--ramp', type=float, default=8)
parser.add_argument('--limit', help='a layer whose alpha bounds the result instead of the input (to grow a part)')
args = parser.parse_args()

center = np.array([float(v) for v in args.center.split(',')])
toward = np.array([float(v) for v in args.toward.split(',')])
axis = (toward - center) / np.linalg.norm(toward - center)
pixels = np.asarray(Image.open(args.layer).convert('RGBA')).astype(np.float64)
h, w = pixels.shape[:2]
alpha = pixels[..., 3:] / 255
premultiplied = np.dstack([pixels[..., :3] * alpha, pixels[..., 3:]])


def scale_at(along):
    t = np.clip((along + args.ramp) / (2 * args.ramp), 0, 1)
    return 1 + (args.scale - 1) * t


ys, xs = np.mgrid[0:h, 0:w].astype(np.float64)
offset = np.dstack([xs - center[0], ys - center[1]])
along_out = offset @ axis
src = offset.copy()
for _ in range(6):  # the scale belongs to the source point: settle it by iteration
    s = scale_at(src @ axis)
    src = offset / s[..., None]
coords = [center[1] + src[..., 1], center[0] + src[..., 0]]
warped = np.dstack([ndimage.map_coordinates(premultiplied[..., c], coords, order=1, cval=0) for c in range(4)])
a = warped[..., 3:] / 255
rgb = np.where(a > 0, warped[..., :3] / np.maximum(a, 1e-6), 0)
out = np.dstack([rgb, warped[..., 3:]])
bound = np.asarray(Image.open(args.limit).convert('RGBA')).astype(np.float64)[..., 3] if args.limit else pixels[..., 3]
out[..., 3] = np.minimum(out[..., 3], bound)
out[out[..., 3] == 0] = 0
keep = along_out < -args.ramp
out[keep] = pixels[keep]
Image.fromarray(out.round().clip(0, 255).astype(np.uint8), 'RGBA').save(args.out)
