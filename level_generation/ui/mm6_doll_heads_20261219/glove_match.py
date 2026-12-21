"""Match the colour of a layer's glove (its blue pixels) to a reference layer's glove: mean and spread per channel.

usage: python glove_match.py <layer.png> <reference.png> <out.png>

Glove pixels: opaque and clearly blue (b above r and g); skin, gold and the background stay as they are.
The change eases in over pixels that are only a little blue, so trim and skin edges keep their colour.
"""
import sys

import numpy as np
from PIL import Image


def blueness(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return np.clip((b - np.maximum(r, g) - 8) / 20, 0, 1) * (a[..., 3] > 128)


layer = np.asarray(Image.open(sys.argv[1]).convert('RGBA')).astype(np.float64)
ref = np.asarray(Image.open(sys.argv[2]).convert('RGBA')).astype(np.float64)
w, wr = blueness(layer), blueness(ref)
src, dst = layer[w > 0.99][:, :3], ref[wr > 0.99][:, :3]
mapped = (layer[..., :3] - src.mean(0)) / src.std(0) * dst.std(0) + dst.mean(0)
layer[..., :3] = layer[..., :3] * (1 - w[..., None]) + mapped * w[..., None]
print(sys.argv[1], 'glove mean', src.mean(0).round(), '->', dst.mean(0).round())
Image.fromarray(layer.round().clip(0, 255).astype(np.uint8), 'RGBA').save(sys.argv[3])
