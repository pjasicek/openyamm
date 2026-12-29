"""Another size for a painted doll head, before it is laid onto the body layer.

usage: python head_size.py <painting> <out.png> <scale> --eyes X,Y --chin Y --base Y

The painting is a head_in.py picture (960 x 1320, nine pixels to one of the layer); all places are its pixels. The head
is scaled about the point between the eyes, so every helm keeps its place, down to the chin; from the chin to --base
(the collar) the scale eases back to 1, so neck, hair and braids join the unchanged shoulders without a step.
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage

parser = argparse.ArgumentParser()
parser.add_argument('painting')
parser.add_argument('out')
parser.add_argument('scale', type=float)
parser.add_argument('--eyes', required=True)
parser.add_argument('--chin', type=float, required=True)
parser.add_argument('--base', type=float, required=True)
args = parser.parse_args()

picture = Image.open(args.painting).convert('RGB').resize((960, 1320), Image.LANCZOS)
a = np.asarray(picture).astype(float)
eye_x, eye_y = (float(v) for v in args.eyes.split(','))
chin = eye_y + (args.chin - eye_y) * args.scale
row = np.arange(1320.0)
length = args.base - chin
t = np.clip((row - chin) / length, 0, 1)
# a cubic from the scaled chin (slope 1 / scale) to the unmoved base (slope 1)
neck = ((2 * t ** 3 - 3 * t ** 2 + 1) * args.chin + (t ** 3 - 2 * t ** 2 + t) * length / args.scale
        + (3 * t ** 2 - 2 * t ** 3) * args.base + (t ** 3 - t ** 2) * length)
rows = np.where(row <= chin, eye_y + (row - eye_y) / args.scale, np.where(row >= args.base, row, neck))
assert (np.diff(rows) > 0.2).all(), 'the neck is too short for this scale'
across = 1 / args.scale + (1 - 1 / args.scale) * t * t * (3 - 2 * t)
at = [np.repeat(rows[:, None], 960, 1), eye_x + (np.arange(960)[None] - eye_x) * across[:, None]]
result = np.dstack([ndimage.map_coordinates(a[..., c], at, order=3, mode='nearest') for c in range(3)])
Image.fromarray(result.round().clip(0, 255).astype(np.uint8)).save(args.out)
