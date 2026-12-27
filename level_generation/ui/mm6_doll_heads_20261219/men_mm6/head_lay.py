"""Lay a head painting (head pass on head_box.py's crop) back into the padded pose-A frame.

usage: python men_mm6/head_lay.py <letter> <body frame.png> <head painting.png> <out.png>
The painting is scaled back to the box; it replaces head and neck and fades out over the neck towards the collar,
so the body painting's collar and shoulders stay.
"""
import json
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

m, body_path, head_path, out = sys.argv[1:5]
cx, cy, rx, ry = json.load(open('work/men_mm6/face_rigid.json'))[m]
box = (cx - 170, 40, cx + 170, cy + 200)
body = np.asarray(Image.open(body_path).convert('RGB')).astype(float)
head = Image.open(head_path).convert('RGB').resize((box[2] - box[0], box[3] - box[1]), Image.LANCZOS)
head = np.asarray(head).astype(float)
h, w = head.shape[:2]
ys, xs = np.mgrid[0:h, 0:w]
ys = ys + box[1]
# full weight above the chin+neck line, fading to 0 over 45 rows; side rims fade over 25 px
top_full, fade = cy + 105, 45
wy = np.clip((top_full + fade - ys) / fade, 0, 1)
wx = np.clip(np.minimum(xs, w - 1 - xs) / 25.0, 0, 1)
# Qwen's backdrop (light, grey, often a gradient) reaching in from the crop's rim: keep the body frame's pixels there,
# so the old hair fills the outline instead of a light seam
lum, spread = head.mean(2), head.max(2) - head.min(2)
cand = (spread < 16) & (lum > 90)
labels, _ = ndimage.label(cand)
rim = np.unique(np.concatenate([labels[0], labels[:, 0], labels[:, -1]]))
backdrop = ndimage.binary_dilation(np.isin(labels, rim[rim > 0]), iterations=3)
wgt = ndimage.gaussian_filter(wy * wx * ~backdrop, 2)[..., None]
region = body[box[1]:box[3], box[0]:box[2]]
body[box[1]:box[3], box[0]:box[2]] = region * (1 - wgt) + head * wgt
Image.fromarray(body.clip(0, 255).astype(np.uint8)).save(out)
