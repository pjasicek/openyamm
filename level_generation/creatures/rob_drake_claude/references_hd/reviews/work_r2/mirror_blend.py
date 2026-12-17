"""usage: mirror_blend.py <front.png> <back.png> <out.png>  red=front, cyan=back mirrored horizontally (local contrast)"""
import sys

import numpy as np
from PIL import Image, ImageFilter, ImageOps


def lum(im):
    a = np.asarray(im.convert('RGBA')).astype(float)
    l = a[..., 0] * 0.3 + a[..., 1] * 0.59 + a[..., 2] * 0.11
    bl = np.asarray(Image.fromarray(np.clip(l, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10))).astype(float)
    return np.clip((l - bl) * 3 + 128, 0, 255) * (a[..., 3] / 255.0)


f = Image.open(sys.argv[1])
b = ImageOps.mirror(Image.open(sys.argv[2]))
lf = lum(f)
lb = lum(b)
Image.fromarray(np.stack([lf, lb, lb], axis=-1).astype(np.uint8)).save(sys.argv[3])
