"""Give a doll body layer room above its top row for a crown Qwen completed (prompts/<set>_crown.txt).

usage: python extend_top.py <body.png> <qwen crown.png> <out.png> [--pad 24] [--shift 3] [--blend-rows 6]

The crown input is the body's top 300-pad rows under --pad grey rows, 4x (see README). Qwen moves the head up by
--shift doll pixels; the crown is shifted back, and only the padded rows plus --blend-rows below them come from it.
The layer grows by --pad rows, so the body origin's y in character_data.txt moves up by pad/2 (logical pixels).
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage

parser = argparse.ArgumentParser()
parser.add_argument('body')
parser.add_argument('crown')
parser.add_argument('out')
parser.add_argument('--pad', type=int, default=24)
parser.add_argument('--shift', type=int, default=3)
parser.add_argument('--blend-rows', type=int, default=6)
args = parser.parse_args()

body = np.asarray(Image.open(args.body).convert('RGBA')).astype(np.float64)
height, width = body.shape[:2]
big = np.asarray(Image.open(args.crown).convert('RGB')).astype(np.float64)
big = np.roll(big, args.shift * 4, axis=0)
big[:args.shift * 4] = 128
background = ndimage.binary_opening(np.abs(big - 128).max(axis=2) < 14, iterations=2)
rows = big.shape[0] // 4
alpha = 1.0 - background.reshape(rows, 4, width, 4).mean(axis=(1, 3))
colour = np.asarray(Image.fromarray(big.astype(np.uint8)).resize((width, rows), Image.LANCZOS)).astype(np.float64)
_, (iy, ix) = ndimage.distance_transform_edt(alpha < 0.99, return_indices=True)
crown = np.dstack([colour[iy, ix], alpha * 255])

out = np.zeros((height + args.pad, width, 4))
out[args.pad:] = body
limit = args.pad + args.blend_rows
t = np.clip((np.arange(limit) - args.pad) / args.blend_rows, 0, 1)[:, None, None]
# Blend premultiplied: where the old head is already transparent its colour is black and must not darken the crown.
weight_crown = crown[:limit, :, 3:] * (1 - t)
weight_old = out[:limit, :, 3:] * t
total = weight_crown + weight_old
out[:limit, :, :3] = (crown[:limit, :, :3] * weight_crown + out[:limit, :, :3] * weight_old) / np.maximum(total, 1e-6)
out[:limit, :, 3:] = total
out[out[..., 3] < 1] = 0
Image.fromarray(out.round().clip(0, 255).astype(np.uint8), 'RGBA').save(args.out)
